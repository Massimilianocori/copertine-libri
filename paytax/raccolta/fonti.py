"""Rilegge le fonti ufficiali del sito Payroll Tax by State e scrive paytax/dati/fonti.json.

Uso (dalla radice del repository):
    python3 paytax/raccolta/fonti.py            # rilegge tutte le fonti
    python3 paytax/raccolta/fonti.py nsw_rates  # solo alcune (per id)

Per ogni fonte: codice HTTP, data della lettura, impronta SHA-256 del testo (o dei byte per immagini e PDF), data
"Last updated" se la pagina la scrive, e l'esito di ogni frase cercata ("cerca"). Le frasi sono le cifre e le regole
che il sito pubblica: se una frase sparisce dalla pagina ufficiale, verifica.py dà errore e la cifra va ricontrollata.

Regola: nessun blocco aggirato. Le pagine che rispondono 403 (ATO, ACT Revenue Office, NT Treasury: Cloudflare) sono
segnate "non_letta" con il motivo e i loro dati vengono dal portale congiunto payrolltax.gov.au o dal testo di legge.
"""
import hashlib
import html
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
FILE = RADICE / "dati" / "fonti.json"
UA = "Python-urllib/3 (client semplice, nessun browser)"

# tipo: html (testo della pagina), pdf (pdftotext), csv/testo (testo grezzo), img (solo impronta dei byte)
# chi: chi pubblica la fonte (si mostra nell'elenco delle fonti)
FONTI = {
    # ---------------------------------------------------------------- portale congiunto degli uffici delle entrate
    "portal_rates": {
        "url": "https://www.payrolltax.gov.au/resources",
        "titolo": "Payroll tax rates and thresholds (all states and territories)", "chi": "Australian Revenue Offices (payrolltax.gov.au)",
        "cerca": ["Last updated on: 30/11/2026", "6.75% more than $1.75 million but not more than $20 million",
                  "8.75% more than $150 million", "Annual $1 750 000", "Monthly $145 833.33", "New South Wales 5.45% Annual $1 200 000",
                  "higher payroll tax rate of 6.5% for employers", "Annual $2 500 000 Monthly $208 333",
                  "4.75% $6 500 000 or less 4.95% more than $6 500 000", "1% discount on the rate until 30 June 2030",
                  "Annual $1 300 000 Monthly $108 333", "0% to 4.95% Exceeds $1 500 000 but not $1 700 000", "$600 000",
                  "4% $1 250 001 - $2 000 000 6.1% $2 000 001 or more", "4.85% 1.2125% for regional employers",
                  "Annual $1 000 000 Monthly $83 333", "Additional 0.25% (primary rate) more than $10 million (primary threshold)",
                  "+ 0.5% (additional rate) more than $100 million", "must be lodged by the 21st July each year, except in the ACT, New South Wales and South Australia, where it must be lodged by 28th July"]},
    "portal_lodging": {
        "url": "https://www.payrolltax.gov.au/lodging", "titolo": "Lodging payroll tax returns", "chi": "Australian Revenue Offices (payrolltax.gov.au)",
        "cerca": ["Monthly returns are due on the 7th of the following month", "except in the Northern Territory, where it needs to be lodged by 21st May",
                  "lodgement and payment of returns will be accepted on the next business day", "only the DGE is entitled to the threshold/deduction"]},
    "portal_registration": {
        "url": "https://www.payrolltax.gov.au/registration", "titolo": "Registration", "chi": "Australian Revenue Offices (payrolltax.gov.au)",
        "cerca": ["you must register with each state and territory where you pay taxable wages",
                  "Employers who voluntarily declare their liabilities may receive significantly lower penalties than those who do not"]},
    "portal_about": {
        "url": "https://www.payrolltax.gov.au/", "titolo": "About Payroll Tax Australia", "chi": "Australian Revenue Offices (payrolltax.gov.au)",
        "cerca": ["Payroll tax is levied on wages paid or payable by an employer to its employees when the total taxable wages of an employer (or group of employers) exceeds a threshold amount",
                  "Payroll tax is self-assessed and lodged by the employer",
                  "Payroll tax is administered by revenue offices in each individual state or territory"]},
    # ---------------------------------------------------------------- New South Wales
    "nsw_rates": {
        "url": "https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/payroll-tax/lodge-and-pay-returns/thresholds-and-rates",
        "titolo": "Payroll tax thresholds and rates", "chi": "Revenue NSW",
        "cerca": ["Last updated: 01 July 2026", "1 July 2026 – 30 June 2027 $1,200,000 5.45%", "28 $92,055 30 $98,630 31 $101,918",
                  "$1,200,000 x (184 ÷ 365) = $604,931.51", "2025-26 threshold $360,000", "$400,000 x (184 ÷ 365) = $201,643.84",
                  "1 July 2022 – 30 June 2023 $1,200,000 5.45%"]},
    "nsw_interstate": {
        "url": "https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/payroll-tax/taxable-wages/interstate-wages",
        "titolo": "Payroll tax and interstate wages", "chi": "Revenue NSW",
        "cerca": ["$400,000 = ($1,000,000 ÷ $3,000,000) x $1,200,000", "Your annual tax-free threshold would currently be $960,000"]},
    "nsw_keydates": {
        "url": "https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/payroll-tax/lodge-and-pay-returns/key-dates",
        "titolo": "Key dates for payroll tax", "chi": "Revenue NSW",
        "cerca": ["July monthly return 7 August 2026", "December monthly return 14 January 2027", "2027 Annual return 28 July 2027"]},
    "nsw_register": {
        "url": "https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/payroll-tax/registration/register-for-payroll-tax",
        "titolo": "Register for payroll tax", "chi": "Revenue NSW",
        "cerca": ["register for payroll tax within 7 days after the month when your total Australian wages go above the monthly threshold"]},
    "nsw_grouping": {
        "url": "https://www.revenue.nsw.gov.au/taxes-duties-levies-royalties/payroll-tax/grouping",
        "titolo": "Payroll tax grouping", "chi": "Revenue NSW", "cerca": ["group"]},
    "nsw_calc": {
        "url": "https://apps09.revenue.nsw.gov.au/erevenue/calculators/payrolltax.php",
        "titolo": "Payroll tax calculator", "chi": "Revenue NSW", "cerca": []},
    # ---------------------------------------------------------------- Victoria
    "vic_rates": {
        "url": "https://www.sro.vic.gov.au/payroll-tax-current-rates", "titolo": "Payroll tax (current rates)", "chi": "State Revenue Office Victoria",
        "cerca": ["From 1 July 2025 onward $1,000,000 $83,333 4.85% 1.2125% for regional Victorian employers",
                  "From 1 July 2025 and each subsequent financial year it is 50%", "Businesses with a national payroll above $10 million will pay a combined 1%",
                  "Businesses with a national payroll above $100 million will pay a combined 2%", "Updated: 29 September 2026",
                  "between $3,000,000 and $5,000,000 are eligible for a reduced deduction"]},
    "vic_csv": {
        "url": "https://www.sro.vic.gov.au/sites/default/files/2026-07/ptx-rates-from-1-July-2025.csv", "tipo": "csv",
        "titolo": "Payroll tax rates from 1 July 2025 (CSV)", "chi": "State Revenue Office Victoria",
        "cerca": ['"$1,000,000","$83,333",4.85% and 1.2125% for regional Victorian employers']},
    "vic_phase": {
        "url": "https://www.sro.vic.gov.au/businesses-and-organisations/payroll-tax/thresholds-and-grouping/threshold-and-phase-out-rate",
        "titolo": "Threshold and phase-out rate", "chi": "State Revenue Office Victoria",
        "cerca": ["50% from the 2025-26 financial year onwards", "The employer is entitled to a payroll tax-free threshold of $360,000",
                  "The employer is entitled to a payroll tax-free threshold of $210,030", "Step 2: Multiply $3 million by the percentage of Victorian wages"]},
    "vic_regional": {
        "url": "https://www.sro.vic.gov.au/businesses-and-organisations/payroll-tax/industries-and-locations/regional-employers",
        "titolo": "Regional employers", "chi": "State Revenue Office Victoria",
        "cerca": ["the regional employer rate of payroll tax is 1.2125%", "you must pay at least 85% of your Victorian taxable wages to regional employees"]},
    "vic_surcharges": {
        "url": "https://www.sro.vic.gov.au/businesses-and-organisations/payroll-tax/thresholds-and-grouping/payroll-tax-surcharges",
        "titolo": "Payroll tax surcharges", "chi": "State Revenue Office Victoria",
        "cerca": ["Over $10 million 0.5% 0.5% 1%", "Over $100 million Additional 0.5% Additional 0.5% 2%", "$10,000,000 × 230 ÷ 365 = $6,301,370",
                  "= $5,333,333.33", "The surcharges only apply to Victorian taxable wages above the relevant thresholds"]},
    "vic_hist": {
        "url": "https://www.sro.vic.gov.au/about-us/rates-and-statistics/historical-rates/payroll-tax-historical-rates",
        "titolo": "Payroll tax (historical rates)", "chi": "State Revenue Office Victoria",
        "cerca": ["1 July 2024 to 30 June 2025 900,000 75,000 4.85 1.2125 (regional)", "1 July 2021 to 30 June 2024 700,000 58,333 4.85 1.2125 (regional)"]},
    "vic_act": {
        "url": "https://content.legislation.vic.gov.au/sites/default/files/2026-05/07-26aa041-authorised.pdf", "tipo": "pdf",
        "titolo": "Payroll Tax Act 2007 (Vic), authorised version 041, Schedule 1 cl 1, 1A, 5 and 7A", "chi": "Victorian Legislation",
        "cerca": ["APT or annual phase out threshold means, for the financial year commencing on 1 July 2024 and each subsequent financial year—$3 000 000",
                  "for the financial year commencing on 1 July 2025 and each subsequent financial year—50%", "where ND is the lesser of the following amounts",
                  "if the amount calculated in accordance with the formula in paragraph (a) of the definition of the variable ND is an amount that is less than zero, the amount is taken to be zero",
                  "the first surcharge threshold amount or STA1 for an employer or a group of employers is the amount calculated in accordance with the following formula— $10 million"]},
    "vic_grouping": {
        "url": "https://www.sro.vic.gov.au/businesses-and-organisations/payroll-tax/thresholds-and-grouping/grouping",
        "titolo": "Grouping", "chi": "State Revenue Office Victoria", "cerca": ["Businesses may be grouped for payroll tax if they share ownership, control or employees"]},
    "vic_monthly": {
        "url": "https://www.sro.vic.gov.au/businesses-and-organisations/payroll-tax/managing-your-payroll-tax/lodge-your-monthly-return",
        "titolo": "Lodge your monthly return", "chi": "State Revenue Office Victoria", "cerca": ["you must pay by the 7th of the next month", "or the next business day if the 7th falls on a weekend or public holiday"]},
    "vic_annual": {
        "url": "https://www.sro.vic.gov.au/businesses-and-organisations/payroll-tax/managing-your-payroll-tax/lodge-your-annual-reconciliation",
        "titolo": "Lodge your annual reconciliation", "chi": "State Revenue Office Victoria", "cerca": ["You must lodge and pay your annual return by 21 July"]},
    "vic_register": {
        "url": "https://www.sro.vic.gov.au/businesses-and-organisations/payroll-tax/managing-your-payroll-tax/register-payroll-tax",
        "titolo": "Register for payroll tax", "chi": "State Revenue Office Victoria", "cerca": ["You must register for payroll tax if you pay wages in Victoria"]},
    # ---------------------------------------------------------------- Queensland
    "qld_rates": {
        "url": "https://qro.qld.gov.au/payroll-tax/calculate/rates-thresholds/", "titolo": "Payroll tax rates and thresholds", "chi": "Queensland Revenue Office",
        "cerca": ["4.75% for employers or groups of employers who pay $6.5 million or less in Australian taxable wages",
                  "4.95% for employers or groups of employers who pay more than $6.5 million", "The current threshold is $1.3 million",
                  "the $1.3 million threshold is calculated proportionately on the number of days"]},
    "qld_deductions": {
        "url": "https://qro.qld.gov.au/payroll-tax/calculate/deductions/", "titolo": "Payroll tax deductions", "chi": "Queensland Revenue Office",
        "cerca": ["the deduction reduces by $1 for every $7 of taxable wages over this amount", "The deduction reduces to zero when your Australian taxable wages reach $10.4 million",
                  "yearly taxable wages from $1,300,000 to $10,400,000", "Queensland taxable wages $1,356,789 Australian taxable wages $1,789,776"]},
    "qld_deduction_example": {
        "url": "https://qro.qld.gov.au/files/AD-July-2023.png", "tipo": "img",
        "titolo": "Worked example image: annual deduction (Q $1,356,789 of A $1,789,776 → $932,460)", "chi": "Queensland Revenue Office", "cerca": []},
    "qld_regional": {
        "url": "https://qro.qld.gov.au/payroll-tax/calculate/regional-discount/", "titolo": "Payroll tax discount for regional businesses", "chi": "Queensland Revenue Office",
        "cerca": ["3.75% for employers or groups of employers who pay $6.5 million or less", "The discount does not apply for employers who pay more than $350 million",
                  "These rates apply from 1 July 2019 to 30 June 2030", "pay at least 85% of your Queensland taxable wages to regional employees"]},
    "qld_mhl": {
        "url": "https://qro.qld.gov.au/payroll-tax/mental-health-levy/calculating/", "titolo": "Calculating the mental health levy", "chi": "Queensland Revenue Office",
        "cerca": ["$255,000 + $60,000 = $315,000", "= $3,750 (annual mental health levy liability)", "= $48,750 (annual mental health levy liability)",
                  "The levy is then applied proportionately to Queensland taxable wages that exceed the thresholds"]},
    "qld_calcs": {
        "url": "https://qro.qld.gov.au/payroll-tax/calculate/calculators/", "titolo": "Payroll tax calculators", "chi": "Queensland Revenue Office",
        "cerca": ["(Total Queensland taxable wages – Deduction) × Payroll tax rate = Payroll tax liability"]},
    "qld_due": {
        "url": "https://qro.qld.gov.au/payroll-tax/returns/due-dates/", "titolo": "Payroll tax due dates", "chi": "Queensland Revenue Office",
        "cerca": ["7 August 2026 July 2026 monthly periodic", "7 December 2026 November 2026 monthly periodic", "14 January 2027 December 2026", "21 July 2027 2026–27 annual return",
                  "If a due date is on a weekend or a public holiday, the due date is the next business day",
                  # 29/12/2026: tutte le righe mensili del calendario 2026-27, per il calendario generato di /due-dates/
                  "7 September 2026 August 2026 monthly periodic", "7 October 2026 September 2026 monthly periodic", "9 November 2026 October 2026 monthly periodic",
                  "8 February 2027 January 2027 monthly periodic", "8 March 2027 February 2027 monthly periodic", "7 April 2027 March 2027 monthly periodic",
                  "7 May 2027 April 2027 monthly periodic", "7 June 2027 May 2027 monthly periodic"]},
    "qld_register": {
        "url": "https://qro.qld.gov.au/payroll-tax/register/", "titolo": "Register for payroll tax", "chi": "Queensland Revenue Office",
        "cerca": ["You must register within 7 days of the first month that your or your group’s Australian wages exceed $25,000 a week"]},
    "qld_grouping": {
        "url": "https://qro.qld.gov.au/payroll-tax/liability/grouping/", "titolo": "Grouping", "chi": "Queensland Revenue Office", "cerca": ["group"]},
    "qld_amnesty": {
        "url": "https://qro.qld.gov.au/2026/11/payroll-tax-regional-discount-amnesty/", "titolo": "Payroll tax amnesty for regional employers", "chi": "Queensland Revenue Office",
        "cerca": ["The amnesty period will last up until 31 December 2026"]},
    "qld_hoola": {
        "url": "https://qro.qld.gov.au/2026/11/home-ownership-other-legislation-overview/", "titolo": "Home Ownership and Other Legislation Amendment Act 2026: overview", "chi": "Queensland Revenue Office",
        "cerca": ["The Home Ownership and Other Legislation Amendment Act 2026 received Royal Assent on 22 October 2026",
                  "Payroll Tax Act 1971 Confirms that the Commissioner of State Revenue may exclude a set of persons from a group"]},
    "qld_act": {
        "url": "https://www.legislation.qld.gov.au/view/whole/html/inforce/current/act-1971-037", "titolo": "Payroll Tax Act 1971 (Qld)", "chi": "Queensland Legislation",
        "cerca": ["K means 1,300,000", "(a) for an annual return period—$6,500,000", "(a) for an annual return period—$350,000,000"]},
    "qld_act_formula": {
        "url": "https://www.legislation.qld.gov.au/image/_1b934ee2-07b2-4998-ac61-dbd46abb5ebe.gif", "tipo": "img",
        "titolo": "Payroll Tax Act 1971 (Qld), s 29: annual deduction formula (image)", "chi": "Queensland Legislation", "cerca": []},
    # ---------------------------------------------------------------- Western Australia
    "wa_calc": {
        "url": "https://www.wa.gov.au/government/multi-step-guides/payroll-tax-employer-guide/calculation-payroll-tax-employer-guide",
        "titolo": "Calculation: Payroll Tax Employer Guide", "chi": "Department of Treasury and Finance (WA)",
        "cerca": ["The payroll tax rate is 5.5% on the taxable wages paid by employers or groups of employers", "This can be simplified to 2/13",
                  "$1,000,000 - [($1,200,000 - $1,000,000) X (2/13)] = $969,231", "Payroll tax of $6,600 will apply during this period", "Last updated: 2 June 2026",
                  "upper threshold of $7,500,000"]},
    "wa_interstate": {
        "url": "https://www.wa.gov.au/government/multi-step-guides/payroll-tax-employer-guide/calculation-payroll-tax-employer-guide/interstate-non-group-employer-payroll-tax",
        "titolo": "Interstate non-group employer: Payroll tax", "chi": "Department of Treasury and Finance (WA)",
        "cerca": ["$538,462 x 0.25 = $134,616", "$865,384 x 5.5% = $47,596.12"]},
    "wa_local": {
        "url": "https://www.wa.gov.au/government/multi-step-guides/payroll-tax-employer-guide/calculation-payroll-tax-employer-guide/local-non-group-employer-payroll-tax",
        "titolo": "Local non-group employer: Payroll tax", "chi": "Department of Treasury and Finance (WA)", "cerca": ["$230,769 x 5.5% = $12,692.30"]},
    "wa_returns": {
        "url": "https://www.wa.gov.au/government/multi-step-guides/payroll-tax-employer-guide/returns-payroll-tax-employer-guide",
        "titolo": "Returns: Payroll Tax Employer Guide", "chi": "Department of Treasury and Finance (WA)",
        "cerca": ["The due date for lodging a return is the 7th day of the month immediately following the end of the period to which the return relates", "the monthly return for April must be lodged by 7 May", "Annual reconciliation returns, together with the June return, are due on or before 21 July"]},
    "wa_register": {
        "url": "https://www.wa.gov.au/government/multi-step-guides/payroll-tax-employer-guide/registration-payroll-tax-employer-guide",
        "titolo": "Registration: Payroll Tax Employer Guide", "chi": "Department of Treasury and Finance (WA)",
        "cerca": ["Register within seven days after the end of the month in which"]},
    "wa_grouping": {
        "url": "https://www.wa.gov.au/government/multi-step-guides/payroll-tax-employer-guide/grouping-payroll-tax-employer-guide",
        "titolo": "Grouping: Payroll Tax Employer Guide", "chi": "Department of Treasury and Finance (WA)", "cerca": ["group"]},
    "wa_act": {
        "url": "https://www.legislation.wa.gov.au/legislation/statutes.nsf/RedirectURL?OpenAgent&query=mrdoc_42096.pdf", "tipo": "pdf",
        "titolo": "Pay-roll Tax Assessment Act 2002 (WA), ss 8, 10, 13", "chi": "WA Legislation",
        "cerca": ["The annual threshold amount for a financial year beginning on or after 1 July 2020 is $1 000 000",
                  "The upper threshold amount for a financial year beginning on or after 1 July 2020 is $7 500 000",
                  "AAT is the apportioned annual threshold amount for the part-year"]},
    "wa_calculator": {
        "url": "https://apps.osr.wa.gov.au/portal/0/calculators/payrolltax", "titolo": "Payroll tax calculator", "chi": "RevenueWA", "cerca": []},
    # ---------------------------------------------------------------- South Australia
    "sa_rates": {
        "url": "https://www.revenuesa.sa.gov.au/payrolltax/rates-and-thresholds", "titolo": "Rates and thresholds", "chi": "RevenueSA",
        "cerca": ["from 1 January 2019 nil variable from 0% to 4.95% 4.95%", "from 1 January 2019 $1,500,000 per annum (equivalent to $28,846 per week or $125,000 per month)",
                  "from 1 July 2009 $600,000 $50,000"]},
    "sa_how": {
        "url": "https://www.revenuesa.sa.gov.au/payrolltax/how-is-payroll-tax-calculated", "titolo": "How is payroll tax calculated?", "chi": "RevenueSA",
        "cerca": ["X 365 = Annualised wages of $1,729,857", "the employer would be eligible to claim an annual deduction entitlement of $200,000 in South Australia"]},
    "sa_table": {
        "url": "https://www.revenuesa.sa.gov.au/__data/assets/pdf_file/0007/205459/PRT-Rate-Table.pdf", "tipo": "pdf",
        "titolo": "Payroll Tax Rate Table from 1 January 2019 (indicative)", "chi": "RevenueSA",
        "cerca": ["Payroll Tax Rate Table - from 1 January 2019", "Rates provided in this table are an indication only"]},
    "sa_act": {
        "url": "https://www.legislation.sa.gov.au/_legislation-documents/lz/c/a/payroll-tax-act-2009/current/2009.22.auth.pdf", "tipo": "pdf",
        "titolo": "Payroll Tax Act 2009 (SA), Schedule 1", "chi": "South Australian Legislation",
        "cerca": ["EA is $600 000", "TA or threshold amount is $1 500 000", "R is 4.95%", "more than $1 700 000, R is 4.95%"]},
    "sa_returns": {
        "url": "https://www.revenuesa.sa.gov.au/payrolltax/returns-and-annual-reconciliation", "titolo": "Returns and annual reconciliation", "chi": "RevenueSA",
        "cerca": ["The due date for completion and lodgement of the annual reconciliation return is 28 July", "Annual Reconciliation 2026-27 Wednesday 28 July 2027"]},
    "sa_register": {
        "url": "https://www.revenuesa.sa.gov.au/payrolltax/register-for-payroll-tax", "titolo": "Register for payroll tax", "chi": "RevenueSA",
        "cerca": ["the weekly payroll tax threshold is $28,846"]},
    "sa_grouping": {
        "url": "https://www.revenuesa.sa.gov.au/payrolltax/grouping-of-employers", "titolo": "Grouping of employers", "chi": "RevenueSA", "cerca": ["group"]},
    "sa_nexus": {
        "url": "https://www.revenuesa.sa.gov.au/payrolltax/nexus-provisions", "titolo": "Nexus provisions", "chi": "RevenueSA", "cerca": ["nexus"]},
    "sa_calculator": {
        "url": "https://www.revenuesaonline.sa.gov.au/external/prt/calculator.xhtml", "titolo": "Payroll tax calculator", "chi": "RevenueSA Online", "cerca": []},
    # ---------------------------------------------------------------- Tasmania
    "tas_rates": {
        "url": "https://www.sro.tas.gov.au/payroll-tax/rates-thresholds", "titolo": "Rates and thresholds", "chi": "State Revenue Office of Tasmania",
        "cerca": ["0 to 1 250 000 0 1 250 001 to 2 000 000 4 2 000 001 and above 6.1", "2026-27 financial year"]},
    "tas_guide": {
        "url": "https://www.sro.tas.gov.au/Documents/Annual-Adjustment-Return-Guideline.pdf", "tipo": "pdf",
        "titolo": "Annual Adjustment Return Guideline (worked examples)", "chi": "State Revenue Office of Tasmania",
        "cerca": ["$54 400", "$77 589", "$72 800", "$112 523", "$44 741", "$76 466", "$116 153"]},
    "tas_act": {
        "url": "https://www.legislation.tas.gov.au/view/whole/html/inforce/current/act-2008-016", "titolo": "Payroll Tax Act 2008 (Tas), Schedule 1", "chi": "Tasmanian Legislation",
        "cerca": ["R 1 is 4%", "R 2 is 6.1%", "TA or threshold amount is $1 250 000", "TTB or top tax bracket threshold is $2 000 000"]},
    "tas_act_formula": {
        "url": "https://www.legislation.tas.gov.au/image/taxma184s5.gif", "tipo": "img",
        "titolo": "Payroll Tax Act 2008 (Tas), sch 1 cl 4(5): formula above the subsequent threshold (image)", "chi": "Tasmanian Legislation", "cerca": []},
    "tas_lodge": {
        "url": "https://www.sro.tas.gov.au/payroll-tax/lodge-your-return", "titolo": "Lodge your return", "chi": "State Revenue Office of Tasmania",
        "cerca": ["Returns must be lodged by the 7th of the month following", "The AAR must be lodged by 21 July each year"]},
    "tas_register": {
        "url": "https://www.sro.tas.gov.au/payroll-tax/Registration", "titolo": "Registration", "chi": "State Revenue Office of Tasmania",
        "cerca": ["$24 038.00 per week during a month"]},
    "tas_grouping": {
        "url": "https://www.sro.tas.gov.au/payroll-tax/grouping-de-grouping", "titolo": "Grouping and de-grouping", "chi": "State Revenue Office of Tasmania", "cerca": ["group"]},
    "tas_calculator": {
        "url": "https://www.tro.tas.gov.au/Home/CalculatorPayrollTax", "titolo": "Payroll tax thresholds calculator", "chi": "Tasmanian Revenue Online", "cerca": []},
    # ---------------------------------------------------------------- Australian Capital Territory
    "act_det2026": {
        "url": "https://www.legislation.act.gov.au/DownloadFile/di/2026-151/current/PDF/2026-151.PDF", "tipo": "pdf",
        "titolo": "Taxation Administration (Amounts and Rates—Payroll Tax) Determination 2026 (DI2026-151)", "chi": "ACT Legislation Register",
        "cerca": ["The annual threshold amount for the purposes of schedule 1 of the Act is $1 750 000", "The monthly threshold amount for the purposes of section 86 of the Act is $145 833.33",
                  "more than $1.75 million but not more than $20 million 6.75 per cent", "more than $20 million but not more than $50 million 6.85 per cent",
                  "more than $50 million but not more than $100 million 7.35 per cent", "more than $100 million but not more than $150 million 7.85 per cent",
                  "more than $150 million 8.75 per cent", "capped at 6.85 per cent"]},
    "act_es2026": {
        "url": "https://www.legislation.act.gov.au/DownloadFile/es/db_74770/current/PDF/db_74770.PDF", "tipo": "pdf",
        "titolo": "Explanatory statement to the Payroll Tax Determination 2026", "chi": "ACT Legislation Register",
        "cerca": ["Payroll tax is collected monthly, but it is an annual tax based on Australia-wide wages",
                  "From 1 July 2026 the payroll tax surcharge, that applied for larger employers, has been incorporated into the general rate"]},
    "act_act": {
        "url": "https://www.legislation.act.gov.au/DownloadFile/a/2011-18/current/PDF/2011-18.PDF", "tipo": "pdf",
        "titolo": "Payroll Tax Act 2011 (ACT), Schedule 1 and s 9", "chi": "ACT Legislation Register",
        "cerca": ["TA (or threshold amount) means the amount determined under the Taxation Administration Act 1999, section 139 for this schedule",
                  "within 28 days after the end of June"]},
    "act_det2025": {
        "url": "https://www.legislation.act.gov.au/DownloadFile/di/2025-161/20250701-87703/PDF/2025-161.PDF", "tipo": "pdf",
        "titolo": "Payroll Tax Determination 2025 (DI2025-161), now revoked", "chi": "ACT Legislation Register",
        "cerca": ["The annual threshold amount for the purposes of schedule 1 of the Act is $2 000 000", "more than $100 million 6.85 per cent 1.00 per cent"]},
    "act_det2024": {
        "url": "https://www.legislation.act.gov.au/DownloadFile/di/2024-173/20240701-84146/PDF/2024-173.PDF", "tipo": "pdf",
        "titolo": "Payroll Tax Determination 2024 (DI2024-173), now revoked", "chi": "ACT Legislation Register",
        "cerca": ["more than $100 million 6.85 per cent 0.50 per cent"]},
    "act_det2016": {
        "url": "https://www.legislation.act.gov.au/DownloadFile/di/2016-145/20160701-63940/PDF/2016-145.PDF", "tipo": "pdf",
        "titolo": "Payroll Tax Determination 2016 (No 1) (DI2016-145), now revoked", "chi": "ACT Legislation Register",
        "cerca": ["is $2 000 000", "6.85%"]},
    "act_revenue": {
        "url": "https://www.revenue.act.gov.au/payroll-tax", "titolo": "Payroll tax", "chi": "ACT Revenue Office", "cerca": [],
        "non_letta": True, "motivo": "answers 403 (Cloudflare check) to our server; figures taken from the joint portal and the ACT legislation register"},
    # ---------------------------------------------------------------- Northern Territory
    "nt_act": {
        "url": "https://legislation.nt.gov.au/api/sitecore/Act/PDF?id=12078", "tipo": "pdf",
        "titolo": "Payroll Tax Act 2009 (NT), as in force at 1 July 2026", "chi": "Northern Territory Legislation",
        "cerca": ["As in force at 1 July 2026", "the rate of payroll tax is 5.5%", "is 6.5% if either", "the threshold amount is $100 000 000",
                  "TA or threshold amount means $2 500 000", "AD or annual deduction means", "within 21 days after the end of the month",
                  "within 21 days after the end of each month (except June)"]},
    "nt_treasury": {
        "url": "https://treasury.nt.gov.au/dtf/territory-revenue-office/payroll-tax", "titolo": "Payroll tax", "chi": "Territory Revenue Office (NT)", "cerca": [],
        "non_letta": True, "motivo": "answers 403 (Cloudflare check) to our server; figures taken from the joint portal and the Payroll Tax Act 2009"},
    # ---------------------------------------------------------------- Payday Super (Commonwealth)
    "payday_act": {
        "url": "https://www.legislation.gov.au/C2025A00057/asmade/2025-11-06/text/1/epub/OEBPS/document_1/document_1.html",
        "titolo": "Treasury Laws Amendment (Payday Superannuation) Act 2025 (No. 57, 2025)", "chi": "Federal Register of Legislation",
        "cerca": ["[ Assented to 6 November 2025 ]", "1 July 2026", "ending on the seventh business day after the QE day",
                  "ending on the 20th business day after the QE day", "charge percentage means 12", "definition of quarterly salary or wages base", "Omit “a quarter that ended”, substitute “a QE day”",
                  "The employer’s administrative uplift amount for the QE day is equal to 60%", "definition of approved clearing house",
                  "period ending on the day before the current QE day", "general interest charge rate has the same meaning as in section 8AAD of the Taxation Administration Act 1953",
                  "Lodging a statement in the approved form can reduce the employer’s administrative uplift amount",
                  "a day which is a public holiday for the whole of: (i) any State; or (ii) the Australian Capital Territory; or (iii) the Northern Territory",
                  # 7/12/2026: regole di passaggio (ultimo trimestre aprile-giugno 2026) per /payday-super/#due-dates
                  "The new Act applies in relation to a QE day that is 1 July 2026 or a later day.",
                  "the contribution is made on a day (the contribution day ) between 1 July 2026 and 28 July 2026",
                  "for the employee for the quarter ending on 30 June 2026",
                  "This means the late payment offset will not be available for the quarter ending on 30 June 2026"]},
    # ---------------------------------------------------------------- aliquota del super guarantee (7/12/2026), /super-guarantee-rate/
    # Superannuation Guarantee (Administration) Act 1992 sul Federal Register of Legislation, quattro versioni del testo:
    # la compilazione in vigore dal 1/7/2026 (senza più la tabella per anno), la n. 77 (ultima con la tabella della s 19),
    # quella del 2012 (9 % fisso e il calendario del 2012 non ancora in vigore) e il testo originale del 1992.
    "super_rate_now": {
        "url": "https://www.legislation.gov.au/C2004A04402/2026-07-01/2026-07-01/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Superannuation Guarantee (Administration) Act 1992, Compilation No. 78 (in force from 1 July 2026)", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 78", "Compilation date: 1 July 2026", "Includes amendments: Act No. 57, 2025", "charge percentage means 12.",
                  "makes a payment of qualifying earnings to or for an employee on a particular day",
                  "(a) the person’s ordinary time earnings; (b) all commissions payable to the person;",
                  "is the following amount (rounded down to the nearest multiple of $10)",
                  "concessional contributions cap is the basic concessional contributions cap"]},
    "super_rate_table": {
        "url": "https://www.legislation.gov.au/C2004A04402/2026-03-27/2026-03-27/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Superannuation Guarantee (Administration) Act 1992, Compilation No. 77 (in force 27 March 2026 to 30 June 2026)", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 77", "Compilation date: 27 March 2026",
                  "(2) The charge percentage for a quarter in a year described in an item of the table is the number specified in column 2 of the item.",
                  "1 Year starting on 1 July 2013 9.25 2 Year starting on 1 July 2014 9.5 3 Year starting on 1 July 2015 9.5 4 Year starting on 1 July 2016 9.5 "
                  "5 Year starting on 1 July 2017 9.5 6 Year starting on 1 July 2018 9.5 7 Year starting on 1 July 2019 9.5 8 Year starting on 1 July 2020 9.5 "
                  "9 Year starting on 1 July 2021 10 10 Year starting on 1 July 2022 10.5 11 Year starting on 1 July 2023 11 12 Year starting on 1 July 2024 11.5 "
                  "13 Year starting on or after 1 July 2025 12",
                  "within the period of 28 days after the end of the quarter", "quarterly salary or wages base"]},
    "super_rate_2012": {
        "url": "https://www.legislation.gov.au/C2004A04402/2012-06-30/2012-06-30/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Superannuation Guarantee (Administration) Act 1992, compilation prepared on 1 August 2012", "chi": "Federal Register of Legislation",
        "cerca": ["This compilation was prepared on 1 August 2012", "(2) The charge percentage is 9.",
                  "Superannuation Guarantee (Administration) Amendment Act 2012 (No. 22, 2012) The following amendments commence on 1 July 2013",
                  "1 Year starting on 1 July 2013 9.25 2 Year starting on 1 July 2014 9.5 3 Year starting on 1 July 2015 10 4 Year starting on 1 July 2016 10.5 "
                  "5 Year starting on 1 July 2017 11 6 Year starting on 1 July 2018 11.5 7 Year starting on or after 1 July 2019 12"]},
    "super_rate_1992": {
        "url": "https://www.legislation.gov.au/C2004A04402/asmade/1992-07-01/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Superannuation Guarantee (Administration) Act 1992 (No. 111, 1992), as made", "chi": "Federal Register of Legislation",
        "cerca": ["In this section, \"base year\" means the 1991-92 year.",
                  "if an employer's annual national payroll for the base year exceeded $1,000,000",
                  "if an employer's annual national payroll for the base year did not exceed $1,000,000",
                  "Year Percentage 1992-93 (1 July-31 December) 4 1992-93 (1 January-30 June) 5 1993-94 5 1994-95 5 1995-96 6 1996-97 6 1997-98 6 1998-99 7 "
                  "1999-2000 7 2000-01 8 2001-02 8 2002-03 and subsequent years 9",
                  "Year Percentage 1992-93 3 1993-94 3 1994-95 4 1995-96 5 1996-97 6 1997-98 6 1998-99 7 1999-2000 7 2000-01 8 2001-02 8 2002-03 and subsequent years 9"]},
    "ato_payday": {
        "url": "https://www.ato.gov.au/businesses-and-organisations/super-for-employers/payday-super", "titolo": "Payday Super", "chi": "Australian Taxation Office", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server; what we write comes from the Act itself"},
    # ---------------------------------------------------------------- Long service leave (11/12/2026)
    # Sezione /long-service-leave/: una fonte ufficiale per Stato, letta con il client semplice. NSW: pagina di NSW Industrial Relations
    # (legislation.nsw.gov.au risponde 403). VIC, QLD, WA, TAS: il testo della legge in vigore. SA, ACT, NT: 403 su tutte le fonti
    # ufficiali provate (non aggirate): nessuna cifra, solo il link.
    "lsl_nsw": {
        "url": "https://www.nsw.gov.au/employment/rights-responsibilities/leave/long-service-leave",
        "titolo": "Long service leave (guidance and FAQs on the Long Service Leave Act 1955)", "chi": "NSW Industrial Relations (nsw.gov.au)",
        "cerca": ["Long service leave is a period of paid leave a worker can take after completing 10 years of continuous service with an employer.",
                  "entitles full-time, part-time and casual workers in NSW to 2 months paid long service leave on completion of 10 years continuous service and one month of paid leave for each additional 5 years' service.",
                  "The LSL Act defines a month as 4 1/3 weeks (4.3333 recurring).",
                  "10 years 8.67 weeks (2 months) of paid long service leave",
                  "Additional 4.33 weeks (one month) of paid long service leave",
                  "20 years’ continuous service = 17.33 weeks (4 months) paid long service leave",
                  "Less than 5 years No entitlement",
                  "Worker is terminated by the employer for any reason other than serious and wilful misconduct",
                  "Worker terminates their employment on account of illness, incapacity, domestic or other pressing necessity",
                  "10+ years Entitled to pro-rata long service leave if employment ends for any reason",
                  "At least 5 years but less than 10 years of continuous service AND their employment ends because",
                  "The employer must pay the worker the amount to which they are entitled immediately upon termination or resignation.",
                  "Dean started working at Blockbuster as a part time worker on 1 November 2009",
                  "The store Dean worked at closed down on 1 May 2015 and Dean’s employment was terminated.",
                  "Dean’s pro-rata entitlement is 4.76 weeks.",
                  "they are entitled to pro-rata long service leave calculated proportionately based on the worker’s total service",
                  "the employer must pay the worker any accrued and untaken long service leave immediately from the date the employment ends",
                  "the employer is required to pay accrued and untaken long service leave to that worker’s personal representative upon the representative’s request",
                  "Private sector (national system) workers who are entitled to long service leave under an award, agreement or pre-modernised award.",
                  "may be eligible for portable long service leave",
                  "An employer may ask a worker to take long service leave by giving the worker at least 1 months’ notice.",
                  "the employer is required to pay the worker any accrued and untaken long service leave provided the worker has continuous service with that employer for at least 5 years",
                  "An employer terminates a worker’s contract of employment and does not re-employ the worker within 2 months.",
                  "Casual workers in NSW are entitled to long service leave under the LSL Act",
                  "A pro-rata long service leave entitlement is a payment made to the worker when their employment ends (instead of the worker taking long service leave).",
                  "Long service leave cannot be cashed out.",
                  "No long service leave payment if the worker’s misconduct was serious AND wilful.",
                  "The period of leave is extended by one day for each public holiday that occurs during their leave.",
                  "The entitlement is measured in weeks not days or hours.",
                  "The employer must keep these records for at least 6 years following the termination of the workers employment"]},
    "lsl_vic": {
        "url": "https://content.legislation.vic.gov.au/sites/default/files/2025-12/18-12aa006-authorised.pdf", "tipo": "pdf",
        "titolo": "Long Service Leave Act 2018 (Vic), authorised version 006, incorporating amendments as at 12 December 2025", "chi": "Victorian Legislation",
        "cerca": ["Authorised Version No. 006", "Authorised Version incorporating amendments as at 12 December 2025",
                  "At any time after completing 7 years of continuous employment with one employer, an employee is entitled to an amount of long service leave on ordinary pay equal to 1/60th of the employee's total period of continuous employment less any period of long service leave taken during that period.",
                  "Long service leave does not include any public holiday occurring, or annual leave taken, during the period when the long service leave is taken.",
                  "the employee is taken to have started long service leave on the day on which the employment ends",
                  "the full amount of the employee's long service leave entitlement, calculated as at the day on which the employment ends, is due and payable to the employee on that day",
                  "the employee's employer must pay to the employee's personal representative the full amount of the long service leave entitlement still owed to the employee",
                  "An employee may make a request to the employee's employer to take long service leave for a period of not less than 1 day.",
                  "An employer may direct an employee to take long service leave at a specified time and for a specified period by giving the employee at least 12 weeks' written notice.",
                  "twice as long as the period to which the employee would otherwise be entitled",
                  "if the employee is re-employed by the employer within 12 weeks after the termination",
                  "if a period of unpaid leave is less than or is 52 weeks, that period",
                  "is entitled under the Construction Industry Long Service Leave Act 1997 to long service leave",
                  "the long service leave entitlements are more favourable under that agreement than those provided by this Act",
                  "An employer must not give an employee a payment in lieu of long service leave, or in lieu of any part of long service leave, except as permitted under this or any other Act or under the relevant fair work instrument.",
                  "If the ordinary pay of an employee who is on long service leave increases, the employee is entitled to be paid at the increased rate from the time of the increase.",
                  "the employee has been employed by the employer on a regular and systematic basis",
                  "An employer may agree to an employee taking long service leave"]},
    "lsl_qld": {
        "url": "https://www.legislation.qld.gov.au/view/whole/html/inforce/current/act-2016-063",
        "titolo": "Industrial Relations Act 2016 (Qld), current version, chapter 2 part 3 division 9 (ss 93 to 110)", "chi": "Queensland Legislation",
        "cerca": ["(a) if the employee has completed 10 years continuous service—8.6667 weeks; and",
                  "after 10 years service, if the employee has completed at least a further 5 years continuous service",
                  "a period that bears to 8.6667 weeks the proportion that the employee’s further period of continuous service bears to 10 years",
                  "An employee who has completed at least 7 years continuous service is entitled to a proportionate payment for long service leave on the termination of the employee’s service.",
                  "if the employee’s service is terminated before the employee has completed 10 years continuous service, the employee is entitled to a proportionate payment only if",
                  "the employee’s service is terminated because of the employee’s death",
                  "a domestic or other pressing necessity",
                  "dismisses the employee for another reason other than the employee’s conduct, capacity or performance",
                  "unfairly dismisses the employee",
                  "the employee had a reasonable expectation that the employment with the employer would continue until the employee had completed at least 10 years continuous service",
                  "Long service leave is exclusive of a public holiday that falls during the period of the leave.",
                  "proportionate payment means a payment equal to the employee’s full pay for a period that represents the same proportion of 8.6667 weeks that the employee’s period of continuous service bears to 10 years.",
                  "give the employee at least 3 months written notice of the date on which the employee must take at least 4 weeks long service leave",
                  "the continuous service ends if the employment is broken by more than 3 months between the end of 1 contract of employment and the start of the next contract of employment",
                  "The commission may order the payment only if satisfied the payment should be made— (a) on compassionate grounds; or (b) on the ground of financial hardship.",
                  "The provisions of the Queensland Employment Standards about long service leave, jury service leave and emergency service leave may apply to employers and employees who are generally covered by the Commonwealth Fair Work Act",
                  "An employee who is entitled to long service leave other than under this Act is entitled to leave that is at least as favourable as the entitlement under this section.",
                  "An employee and employer may agree when the employee will take long service leave.",
                  "the Building and Construction Industry (Portable Long Service Leave) Act 1991"]},
    "lsl_wa": {
        "url": "https://www.legislation.wa.gov.au/legislation/statutes.nsf/RedirectURL?OpenAgent&query=mrdoc_50043.htm",
        "titolo": "Long Service Leave Act 1958 (WA), version 04-n0-00 (current from 1 December 2026 on the WA legislation website)", "chi": "Western Australian Legislation",
        "cerca": ["Long Service Leave Act 1958 04-n0-00",
                  "An employee who has completed at least 10 years of continuous employment is entitled to an amount of long service leave as follows",
                  "(a)in respect of 10 years so completed, 8 2 / 3 weeks;",
                  "(b)in respect of each 5 years’ continuous employment so completed after such 10 years, 4 1 / 3 weeks; and",
                  "Where an employee has completed at least 7 years but less than 10 years of continuous employment, and the employment is terminated",
                  "(a)by the employee’s death; or (b)in any circumstances other than by the employer for serious misconduct, the amount of leave to which the employee is entitled is a proportionate amount on the basis of 8 2 / 3 weeks for 10 years of such continuous employment.",
                  "An employee whose employment is terminated is taken to have commenced long service leave on the day of termination if",
                  "the employer must pay the full amount to which the employee is entitled in respect of the leave to",
                  "if the employee has died — on request, to the employee’s personal representative",
                  "The employee is to give to the employer at least 2 weeks’ notice of the period during which the employee intends to take the long service leave.",
                  "any period of long service leave to which the employee became entitled more than 12 months before that time",
                  "the period of long service leave is increased by one day for each such public holiday",
                  "a benefit is not adequate unless the employee is paid at least the amount of ordinary pay the employee would have received had the employee taken the long service leave or part of the leave",
                  "Nothing in this section enables the employer and employee to reach the agreement before the employee’s entitlement to long service leave has accrued.",
                  "This Act does not apply to an employee who has a separate LSL entitlement to take long service leave and to be paid on termination instead of long service leave that is at least equivalent to the entitlement to WA LSL",
                  "(b)includes a casual or seasonal employee;",
                  "twice as long as the period to which the employee would otherwise be entitled",
                  "half as long as the period to which the employee would otherwise be entitled",
                  "each employment record is retained during the employment of the employee and for not less than 7 years after that",
                  "An employee must not, during any period when the employee is on long service leave, engage in any employment for reward in substitution for the employment from which the employee is on leave."]},
    "lsl_tas": {
        "url": "https://www.legislation.tas.gov.au/view/whole/html/inforce/current/act-1976-095",
        "titolo": "Long Service Leave Act 1976 (Tas), current version", "chi": "Tasmanian Legislation",
        "cerca": ["on the completion by an employee of at least 10 years' continuous employment with his employer",
                  "8 2/3 weeks' long service leave in respect of the first 10 years' continuous employment with his employer; and",
                  "4 1/3 weeks' long service leave in respect of each additional 5 years' continuous employment with his employer; and",
                  "such period of long service leave as bears the same proportion to 8 2/3 weeks as that number of years bears to 10 years",
                  "who has completed 7 years', but has not completed 10 years', continuous employment with his employer such period of long service leave as bears the same proportion to 8 2/3 weeks as the total period of the employee's continuous employment with his employer bears to 10 years.",
                  "(a) an employee who attains the age for retirement; (b) an employee whose employment is terminated on account of illness of such a nature as to justify the termination of that employment; "
                  "(c) an employee who terminates his employment on account of incapacity or domestic or other pressing necessity of such a nature as to justify the termination of that employment; and "
                  "(d) an employee whose employment is terminated by his employer for any reason other than the serious and wilful misconduct of the employee.",
                  "13 weeks' long service leave in respect of every period of 10 years' continuous employment with his employer",
                  "at least 7 years', but less than 10 years', continuous employment with that employer, the employer shall pay to the employee's personal representatives a sum equal to the amount of the employee's ordinary pay for a period equalling 1/60th of the period of his continuous employment.",
                  "the employee shall be deemed to have commenced to take his leave on the date of the termination of employment and to be entitled to be paid by his employer ordinary pay in respect of that leave accordingly",
                  "he may, by agreement with his employer, elect to accept payment in lieu of the period of long service leave to which he is so entitled",
                  "An employer and employee may agree that any accrued entitlement to long service leave shall be taken in 2 periods",
                  "Long service leave under this Act is not inclusive of any trade holiday, public holiday, statutory holiday",
                  "(a) in full when the employee commences his leave; (b) at the same times as it would have been paid if the employee were still on duty; (c) in any other way agreed upon between the employer and the employee",
                  "that leave shall be granted by the employer as soon as practicable after the employee becomes entitled to it, having regard to the needs of the employer's establishment",
                  "benefits that are not less favourable to those employees, or that class of employees, than those prescribed by this Act"]},
    "lsl_sa": {
        "url": "https://www.safework.sa.gov.au/workers/wages-and-conditions/long-service-leave", "titolo": "Long service leave", "chi": "SafeWork SA", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server, as do legislation.sa.gov.au and sa.gov.au; we print no South Australian figure"},
    "lsl_act": {
        "url": "https://www.worksafe.act.gov.au/laws-and-compliance/long-service-leave", "titolo": "Long service leave", "chi": "WorkSafe ACT", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server, and legislation.act.gov.au refuses it too; we print no ACT figure"},
    "lsl_nt": {
        "url": "https://nt.gov.au/employ/for-employees-in-nt/holidays-and-leave/long-service-leave", "titolo": "Long service leave", "chi": "Northern Territory Government", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server, as does legislation.nt.gov.au; we print no Northern Territory figure"},
    # ---------------------------------------------------------------- public holidays 2026 e 2027 (13/12/2026)
    # Le frasi delle sei fonti lette sono quelle di ogni riga di dati/public_holidays.json (raccolta/festivi.py --frasi le ristampa).
    "ph_nsw": {
        "url": "https://www.nsw.gov.au/about-nsw/public-holidays",
        "titolo": "NSW public holidays (2026 and 2027 table, notes and FAQs)", "chi": "NSW Government",
        "cerca": ["New Year's Day Thursday 1 January 2026 Friday 1 January 2027",
                  "Australia Day Monday 26 January 2026 Tuesday 26 January 2027",
                  "Good Friday Friday 3 April 2026 Friday 26 March 2027",
                  "Easter Saturday Saturday 4 April 2026 Saturday 27 March 2027",
                  "Easter Sunday Sunday 5 April 2026 Sunday 28 March 2027",
                  "Easter Monday Monday 6 April 2026 Monday 29 March 2027",
                  "Anzac Day Saturday 25 April 2026 Sunday 25 April 2027",
                  "Additional Day Monday 27 April 2026 Monday 26 April 2027",
                  "King's Birthday Monday 8 June 2026 Monday 14 June 2027",
                  "Bank Holiday Monday 3 August 2026 Monday 2 August 2027",
                  "Labour Day Monday 5 October 2026 Monday 4 October 2027",
                  "Christmas Day Friday 25 December 2026 Saturday 25 December 2027",
                  "Boxing Day Saturday 26 December 2026 Sunday 26 December 2027",
                  "Additional Day Monday 28 December 2026 Tuesday 28 December 2027",
                  "Additional Day Not applicable Monday 27 December 2027",
                  "The Bank Holiday is not a declared public holiday",
                  "Retail bank branches and certain financial institutions are required to remain closed on the first Monday in August (Bank Holiday) unless otherwise exempt",
                  "when Australia Day (26 January) falls on a Saturday or Sunday, there will be no public holiday on that day and instead the following Monday is to be the public holiday",
                  "when New Year's Day, Christmas Day or Boxing Day falls on a Saturday or Sunday there is to be an additional public holiday on the following Monday or Tuesday",
                  "Note that the declaration of a local event day does not make the local event day a public holiday.",
                  "A local public holiday is a declared public holiday for that area for work purposes.",
                  "Importantly, Local Event Days are not a declared public holiday for work purposes.",
                  "The Anzac Day holiday is always recognised and observed on the 25 April every year. This includes when it falls on a weekend.",
                  "In most cases an employee that works on a gazetted public holiday is entitled to extra payment. This is usually in the form of an additional penalty or loading.",
                  "If this is a normal working day for an employee, an extra day must be added to the Long Service Leave period.",
                  "Section 4 of the Public Holidays Act 2010 (the Act) declares the standard public holidays that apply in NSW."]},
    "ph_vic": {
        "url": "https://discover.data.vic.gov.au/dataset/a8bc540d-181b-4fb5-8110-5fe52a04f6a7/resource/caaa47de-8626-46a6-aa28-3d948c15c5d9/download/important-dates-october-2026.csv",
        "titolo": "Victorian Government Important Dates data, file of October 2026 (public holidays published by Business Victoria)", "chi": "Department of Government Services, Victoria (data.vic.gov.au)", "tipo": "csv",
        "cerca": ["PUBLIC_HOLIDAY,New Year's Day,1/01/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Australia Day,26/01/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Labour Day,9/03/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Good Friday,3/04/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Saturday before Easter Sunday,4/04/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Easter Sunday,5/04/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Easter Monday,6/04/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,ANZAC Day,25/04/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,King's Birthday,8/06/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Friday before the AFL grand final,25/09/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Melbourne Cup,3/11/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Christmas Day,25/12/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Boxing Day,26/12/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,Boxing Day,28/12/2026,Business Victoria",
                  "PUBLIC_HOLIDAY,New Year's Day,1/01/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Australia Day,26/01/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Labour Day,8/03/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Good Friday,26/03/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Saturday before Easter Sunday,27/03/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Easter Sunday,28/03/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Easter Monday,29/03/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,ANZAC Day,25/04/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,King's Birthday,14/06/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Melbourne Cup,2/11/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Christmas Day,25/12/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Boxing Day,26/12/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Christmas Day,27/12/2027,Business Victoria",
                  "PUBLIC_HOLIDAY,Boxing Day,28/12/2027,Business Victoria",
                  "As Boxing Day falls on a Saturday, an additional public holiday is given on the following Monday.",
                  "As Christmas Day falls on a Saturday, an additional public holiday is given on the following Monday.",
                  "As Boxing Day falls on a Sunday, an additional public holiday is given on the following Tuesday.",
                  "ANZAC Day is commemorated on the day it falls. There is no replacement holiday when ANZAC Day falls on a weekend.",
                  "Melbourne Cup Day is a public holiday across all of Victoria unless alternate local holiday has been arranged by a non-metro council."]},
    "ph_qld": {
        "url": "https://www.legislation.qld.gov.au/view/whole/html/inforce/current/act-1983-018",
        "titolo": "Holidays Act 1983 (Qld), current text: section 2 and the schedule of public holidays", "chi": "Queensland Legislation",
        "cerca": ["A public holiday is to be observed on 1 January.",
                  "A public holiday is to be observed on— (a) 26 January; or (b) if 26 January is a Saturday or Sunday—the following Monday.",
                  "A public holiday is to be observed on the Friday publicly observed as Good Friday.",
                  "A public holiday is to be observed on the day after Good Friday.",
                  "A public holiday is to be observed on the Sunday following Good Friday.",
                  "A public holiday is to be observed on the Monday following Good Friday.",
                  "A public holiday is to be observed on— (a) 25 April; or (b) if 25 April is a Sunday—the following Monday.",
                  "A public holiday is to be observed on the first Monday in May.",
                  "A public holiday is to be observed on the first Monday in October.",
                  "A public holiday is to be observed for the part of the day on 24 December (Christmas Eve) from 6p.m. to midnight.",
                  "A public holiday is to be observed on 25 December.",
                  "A public holiday is to be observed on 26 December.",
                  "A public holiday is to be observed on 28 December only if 26 December is a Saturday or Sunday.",
                  "A public holiday is to be observed on 27 December only if 25 December is a Saturday or Sunday.",
                  "However, subsection (3) applies only for working out a person’s entitlements under—",
                  "(b) the Fair Work Act 2009 (Cwlth) or a federal industrial instrument; or",
                  "the Minister may by notification published in the Gazette appoint a day or the forenoon or afternoon of a day to be a holiday either throughout the State or within such district as may be specified",
                  "A public holiday is to be observed on 2 January only if 1 January is a Sunday.",
                  "A public holiday is to be observed on 3 January only if 1 January is a Saturday.",
                  "The Minister may, by Gazette notice, substitute another day for a public holiday under section 2 .",
                  "except where the holiday is in respect of an annual agricultural, horticultural or industrial show when it shall also be a public holiday"]},
    "ph_wa": {
        "url": "https://www.wa.gov.au/service/employment/workplace-arrangements/public-holidays-western-australia",
        "titolo": "Public holidays in Western Australia, 2026 to 2029", "chi": "Western Australian Government",
        "cerca": ["New Year's Day Thursday 1 January Friday 1 January",
                  "Australia Day Monday 26 January Tuesday 26 January",
                  "Labour Day Monday 2 March Monday 1 March",
                  "Good Friday Friday 3 April Friday 26 March",
                  "Easter Sunday Sunday 5 April Sunday 28 March",
                  "Easter Monday Monday 6 April Monday 29 March",
                  "Anzac Day Saturday 25 April & Monday 27 April Sunday 25 April & Monday 26 April",
                  "Western Australia Day Monday 1 June Monday 7 June",
                  "King's Birthday Monday 28 September Monday 27 September",
                  "Christmas Day Friday 25 December Saturday 25 December & Monday 27 December",
                  "Boxing Day Saturday 26 December & Monday 28 December Sunday 26 December & Tuesday 28 December",
                  "When New Year’s Day, Anzac Day, or Christmas Day falls on a Saturday or Sunday the next following Monday is also a public holiday.",
                  "When Boxing Day falls on a Saturday the next following Monday is also a public holiday, and when Boxing Day falls on a Sunday or Monday the next following Tuesday is also a public holiday.",
                  "When 26 January (Australia Day) falls on a Saturday or Sunday, the first Monday following 26 January is the public holiday.",
                  "These changes will commence in 2028.",
                  "Easter Saturday will be a public holiday; and",
                  "Some regional areas in WA will hold the King's Birthday 2027 public holiday on an alternative date to coincide with a significant date or event for that area.",
                  "The dates for 2027 will be published when known.",
                  "In these regional areas, the alternative public holiday is observed instead of the public holiday observed in the rest of WA.",
                  "Two systems of employment law operate for the private sector in Western Australia, the state industrial relations system and the national fair work system.",
                  "Pay rates and employment entitlements for public holidays are based on which system covers a particular employee, the employee’s award or agreement coverage, and whether they are full time, part time or casual."]},
    "ph_tas": {
        "url": "https://www.legislation.tas.gov.au/view/whole/html/inforce/current/act-2000-096",
        "titolo": "Statutory Holidays Act 2000 (Tas), current text: sections 4 to 6 and Schedule 1", "chi": "Tasmanian Legislation",
        "cerca": ["(a) New Year's Day (1 January), unless that day falls on a Saturday or Sunday, in which case the Monday following New Year's Day;",
                  "(b) Australia Day (26 January), unless that day falls on a Saturday or Sunday, in which case the following Monday;",
                  "1. Second Monday in February Royal Hobart Regatta All that part of Tasmania south of and including Oatlands and Swansea excluding Bronte Park, Catagunya, Strathgordon, Tarraleah, Wayatinah and the West Coast",
                  "3. First Tuesday in March King Island Show Municipal area of King Island",
                  "(c) the second Monday in March, known as Eight Hours Day or Labour Day;",
                  "(d) Good Friday;",
                  "(e) Easter Monday;",
                  "(g) Anzac Day (25 April);",
                  "10. Friday following the first Thursday in May Agfest Municipal Area of Circular Head",
                  "(h) the second Monday in June, for the anniversary of the birthday of the Sovereign;",
                  "4. Friday preceding first Saturday in October Burnie Show Municipal areas of Burnie, Waratah-Wynyard and West Coast",
                  "5. Thursday preceding second Saturday in October Royal Launceston Show Municipal areas of Break O'Day, Dorset, George Town, Launceston, Meander Valley, Northern Midlands and West Tamar",
                  "6. Friday preceding third Saturday in October Flinders Island Show Municipal area of Flinders",
                  "7. Thursday preceding fourth Saturday in October Royal Hobart Show All that part of Tasmania south of and including Oatlands and Swansea, also Bronte Park, Strathgordon, Tarraleah and Wayatinah, excluding the West Coast",
                  "8. First Monday in November Recreation Day All parts of Tasmania in which a statutory holiday is not observed for the Royal Hobart Regatta",
                  "9. Friday nearest last day in November, but not later than first day in December Devonport Show Municipal areas of Devonport, Kentish and Latrobe",
                  "Christmas Day (25 December);",
                  "(j) Boxing Day (26 December), unless that day falls on a Saturday or Sunday, in which case – (i) the Monday following Boxing Day, if that day falls on a Saturday; or (ii) the Tuesday following Boxing Day, if that day falls on a Sunday.",
                  "[Section 4 Amended by No. 18 of 2026, s. 4, Applied:09 Oct 2026] Easter Sunday;",
                  "if Christmas Day falls on a Saturday, the Monday following Christmas Day;",
                  "This Act does not affect any existing entitlement of any employee in respect of any Saturday, Sunday, statutory holiday, public holiday, bank holiday, or bank part holiday, under any award or registered agreement",
                  "A person to whom this section applies who ordinarily does not work on a Tuesday is not entitled to any payment in respect of, or time off in lieu of, Easter Tuesday, unless he or she works on that day.",
                  "if Christmas Day falls on a Sunday, the Tuesday following Christmas Day;",
                  "The following are statutory holidays to be observed as public holidays generally:",
                  "are statutory holidays to be observed as public holidays for the full day in respect of the occasions specified in column 2 of that Part for the areas of the State specified in column 3 of that Part",
                  "A person to whom this section applies is entitled, without loss of pay, to the following: (a) a holiday on Easter Tuesday;"]},
    "ph_act": {
        "url": "https://www.data.act.gov.au/resource/4kcq-44ad.csv?$limit=1000&$order=date",
        "titolo": "ACT Education Public Holidays and Term Dates (open data file)", "chi": "ACT Government (data.act.gov.au)", "tipo": "csv",
        "cerca": ["\"2026-01-01T00:00:00.000\",\"New Year's Day\"",
                  "\"2026-01-26T00:00:00.000\",\"Australia Day\"",
                  "\"2026-03-09T00:00:00.000\",\"Canberra Day\"",
                  "\"2026-04-03T00:00:00.000\",\"Good Friday\"",
                  "\"2026-04-04T00:00:00.000\",\"Easter Saturday - the day after Good Friday\"",
                  "\"2026-04-05T00:00:00.000\",\"Easter Sunday\"",
                  "\"2026-04-06T00:00:00.000\",\"Easter Monday\"",
                  "\"2026-04-25T00:00:00.000\",\"Anzac Day\"",
                  "\"2026-12-25T00:00:00.000\",\"Christmas Day\"",
                  "\"2026-12-26T00:00:00.000\",\"Boxing Day\"",
                  "\"2027-01-01T00:00:00.000\",\"New Year's Day\"",
                  "\"2027-01-26T00:00:00.000\",\"Australia Day\"",
                  "\"2027-03-08T00:00:00.000\",\"Canberra Day\"",
                  "\"2027-03-26T00:00:00.000\",\"Good Friday\"",
                  "\"2027-03-27T00:00:00.000\",\"Easter Saturday - the day after Good Friday\"",
                  "\"2027-03-28T00:00:00.000\",\"Easter Sunday\"",
                  "\"2027-03-29T00:00:00.000\",\"Easter Monday\"",
                  "\"2027-04-26T00:00:00.000\",\"Anzac Day\"",
                  "\"2027-05-31T00:00:00.000\",\"Reconciliation Day\"",
                  "\"2027-06-14T00:00:00.000\",\"King's Birthday\"",
                  "\"2027-10-04T00:00:00.000\",\"Labour Day\"",
                  "\"2027-12-25T00:00:00.000\",\"Christmas Day\"",
                  "\"2027-12-26T00:00:00.000\",\"Boxing Day\"",
                  "the public holiday is observed on the following Monday 27 December",
                  "the public holiday is observed on the following Tuesday 28 December",
                  "As 27 May (Reconciliation Day) does not fall on a Monday in 2026, the public holiday is observed on the following Monday.",
                  "Takes place on the first Monday on or after 27 May each year the anniversary of the 1967 referendum",
                  "Held on the second Monday of March each year in Canberra",
                  "Celebrated on second Monday in June except in Western Australia and Queensland."]},
    "ph_fwa": {
        "url": "https://www.legislation.gov.au/C2009A00028/2026-07-07/2026-07-07/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Fair Work Act 2009 (Cth), Compilation No. 73 (7 July 2026): sections 16, 89, 98, 114, 115, 116", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 73 Compilation date: 7 July 2026",
                  "An employee is entitled to be absent from his or her employment on a day or part - day that is a public holiday in the place where the employee is based for work purposes.",
                  "However, an employer may request an employee to work on a public holiday if the request is reasonable.",
                  "If an employer requests an employee to work on a public holiday, the employee may refuse the request if: (a) the request is not reasonable; or (b) the refusal is reasonable.",
                  "(a) the nature of the employer’s workplace or enterprise (including its operational requirements), and the nature of the work performed by the employee;",
                  "(b) the employee’s personal circumstances, including family responsibilities;",
                  "(c) whether the employee could reasonably expect that the employer might request work on the public holiday;",
                  "(d) whether the employee is entitled to receive overtime payments, penalty rates or other compensation for, or a level of remuneration that reflects an expectation of, work on the public holiday;",
                  "(f) the amount of notice in advance of the public holiday given by the employer when making the request;",
                  "(i) 1 January (New Year’s Day); (ii) 26 January (Australia Day); (iii) Good Friday; (iv) Easter Monday; (v) 25 April (Anzac Day); (vi) the holiday for the birthday of the Sovereign (on the day on which it is celebrated in a State or Territory or a region of a State or Territory); (vii) 25 December (Christmas Day); (viii) 26 December (Boxing Day);",
                  "declared or prescribed by or under a law of a State or Territory to be observed generally within the State or Territory, or a region of the State or Territory, as a public holiday",
                  "is substituted for a day or part - day that would otherwise be a public holiday because of subsection (1), then the substituted day or part - day is the public holiday",
                  "A modern award or enterprise agreement may include terms providing for an employer and employee to agree on the substitution of a day",
                  "the employer must pay the employee at the employee’s base rate of pay for the employee’s ordinary hours of work on the day or part - day.",
                  "If the employee does not have ordinary hours of work on the public holiday, the employee is not entitled to payment under this section.",
                  "the employee is not entitled to payment if the employee is a casual employee who is not rostered on for the public holiday, or is a part - time employee whose part - time hours do not include the day of the week on which the public holiday occurs.",
                  "The base rate of pay of a national system employee is the rate of pay payable to the employee for his or her ordinary hours of work, but not including any of the following:",
                  "(b) loadings; (c) monetary allowances; (d) overtime or penalty rates; (e) any other separately identifiable amounts.",
                  "the employee is taken not to be on paid annual leave on that public holiday.",
                  "the employee is taken not to be on paid personal/carer’s leave on that public holiday.",
                  "it does exclude State and Territory laws that relate to the rights and obligations of an employee or employer in relation to public holidays",
                  "(e) penalty rates, including for any of the following: (i) employees working unsocial, irregular or unpredictable hours; (ii) employees working on weekends or public holidays; (iii) shift workers;"]},
    "ph_sa": {
        "url": "https://www.safework.sa.gov.au/resources/public-holidays", "titolo": "Public holidays in South Australia", "chi": "SafeWork SA", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server, as do sa.gov.au and legislation.sa.gov.au; we print no South Australian date"},
    "ph_nt": {
        "url": "https://nt.gov.au/nt-public-holidays", "titolo": "Northern Territory public holidays", "chi": "Northern Territory Government", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server, and legislation.nt.gov.au showed a maintenance page; we print no Northern Territory date"},
    "ph_qld_gov": {
        "url": "https://www.qld.gov.au/recreation/travel/holidays/public", "titolo": "Public holidays in Queensland", "chi": "Queensland Government", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server; Queensland dates on this site are worked out from the Holidays Act 1983 instead"},
    "ph_tas_gov": {
        "url": "https://worksafe.tas.gov.au/topics/laws-and-compliance/public-holidays", "titolo": "Public holidays in Tasmania", "chi": "WorkSafe Tasmania", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server; Tasmanian dates on this site are worked out from the Statutory Holidays Act 2000 instead"},
    "ph_vic_gov": {
        "url": "https://business.vic.gov.au/business-information/public-holidays", "titolo": "Victorian public holidays", "chi": "Business Victoria", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server; Victorian dates on this site come from the Victorian Government data file that republishes this list"},
    "ph_act_gov": {
        "url": "https://www.act.gov.au/living-in-the-act/public-holidays-school-terms-and-daylight-saving", "titolo": "Public holidays, school terms and daylight saving", "chi": "ACT Government", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server; ACT dates on this site come from the ACT Government open data file that points to this page"},
    # ---------------------------------------------------------------- Redundancy pay, annual leave loading, casual loading (13/12/2026)
    # Pagine /redundancy-pay/, /annual-leave-loading/, /casual-loading/. Fair Work Act 2009, Compilation No. 73 (7 luglio 2026, l'ultima in
    # vigore il 13/12/2026 secondo l'elenco delle versioni su legislation.gov.au), volumi 1 e 2; sei modern award letti sul sito degli award
    # del Fair Work Ombudsman (awards.fairwork.gov.au, 200). Non letti e non aggirati: ato.gov.au e fwc.gov.au (403), www.fairwork.gov.au
    # (chiude la connessione). Nei testi normalizzati le parole composte escono come «full - time»: le frasi sono copiate così.
    "fw_act_term": {
        "url": "https://www.legislation.gov.au/C2009A00028/2026-07-07/2026-07-07/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Fair Work Act 2009 (Cth), Compilation No. 73 (7 July 2026), Volume 1: sections 16, 18, 22, 23, 55, 61, 117 to 123", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 73 Compilation date: 7 July 2026",
                  "An employer must not terminate an employee’s employment unless the employer has given the employee written notice of the day of the termination (which cannot be before the day the notice is given).",
                  "payment in lieu of notice of at least the amount the employer would have been liable to pay to the employee (or to another person on the employee’s behalf) at the full rate of pay for the hours the employee would have worked had the employment continued until the end of the minimum period of notice.",
                  "Period Employee’s period of continuous service with the employer at the end of the day the notice is given Period 1 Not more than 1 year 1 week 2 More than 1 year but not more than 3 years 2 weeks 3 More than 3 years but not more than 5 years 3 weeks 4 More than 5 years 4 weeks",
                  "then increase the period by 1 week if the employee is over 45 years old and has completed at least 2 years of continuous service with the employer at the end of the day the notice is given.",
                  "A reference in this section to continuous service with the employer does not include periods of employment as a casual employee of the employer.",
                  "An employee is entitled to be paid redundancy pay by the employer if the employee’s employment is terminated: (a) at the employer’s initiative because the employer no longer requires the job done by the employee to be done by anyone, except where this is due to the ordinary and customary turnover of labour; or (b) because of the insolvency or bankruptcy of the employer.",
                  "The amount of the redundancy pay equals the total amount payable to the employee for the redundancy pay period worked out using the following table at the employee’s base rate of pay for his or her ordinary hours of work:",
                  "Redundancy pay period Employee’s period of continuous service with the employer on termination Redundancy pay period 1 At least 1 year but less than 2 years 4 weeks 2 At least 2 years but less than 3 years 6 weeks 3 At least 3 years but less than 4 years 7 weeks 4 At least 4 years but less than 5 years 8 weeks 5 At least 5 years but less than 6 years 10 weeks 6 At least 6 years but less than 7 years 11 weeks 7 At least 7 years but less than 8 years 13 weeks 8 At least 8 years but less than 9 years 14 weeks 9 At least 9 years but less than 10 years 16 weeks 10 At least 10 years 12 weeks",
                  "(a) an employee is entitled to be paid an amount of redundancy pay by the employer because of section 119; and (b) the employer: (i) obtains other acceptable employment for the employee; or (ii) cannot pay the amount.",
                  "On application by the employer, the FWC may determine that the amount of redundancy pay is reduced to a specified amount (which may be nil) that the FWC considers appropriate.",
                  "The amount of redundancy pay to which the employee is entitled under section 119 is the reduced amount specified in the determination.",
                  "Section 119 does not apply to the termination of an employee’s employment if, immediately before the time of the termination, or at the time when the person was given notice of the termination as described in subsection 117(1) (whichever happened first): (a) the employee’s period of continuous service with the employer (other than periods of employment as a casual employee of the employer) is less than 12 months; or (b) the employer is a small business employer.",
                  "A modern award may include a term specifying other situations in which section 119 does not apply to the termination of an employee’s employment.",
                  "Despite subsection (1), an employee whose employment is terminated is entitled to be paid redundancy pay in accordance with this Division if: (a) at the time of the termination, section 119 did not apply to the termination because the employer was a small business employer; and (b) the employer is bankrupt or in liquidation (other than only because of a members’ voluntary winding up); and (c) the employer is a small business employer because the employment of one or more employees was terminated;",
                  "(i) on or after the day that is 6 months before the employer became bankrupt or went into liquidation; or",
                  "(iv) due to the insolvency of the employer.",
                  "is on terms and conditions substantially similar to, and, considered on an overall basis, no less favourable than, the employee’s terms and conditions of employment with the first employer immediately before the termination",
                  "If the FWC is satisfied that subsection (3) operates unfairly to the employee, the FWC may order the first employer to pay the employee a specified amount of redundancy pay (not exceeding the amount that would be payable but for subsection (3)) that the FWC considers appropriate.",
                  "This Division does not apply to any of the following employees: (a) an employee employed for a specified period of time, for a specified task, or for the duration of a specified season; (b) an employee whose employment is terminated because of serious misconduct; (c) a casual employee; (d) an employee (other than an apprentice) to whom a training arrangement applies and whose employment is for a specified period of time or is, for any reason, limited to the duration of the training arrangement; (e) an employee prescribed by the regulations as an employee to whom this Division does not apply.",
                  "Paragraph (1)(a) does not prevent this Division from applying to an employee if a substantial reason for employing the employee as described in that paragraph was to avoid the application of this Division.",
                  "Subdivision A does not apply to: (b) a daily hire employee working in the building and construction industry",
                  "Subdivision B does not apply to: (a) an employee who is an apprentice; or (b) an employee to whom an industry - specific redundancy scheme in a modern award applies;",
                  "A national system employer is a small business employer at a particular time if the employer employs fewer than 15 employees at that time.",
                  "(a) subject to paragraph (b), all employees employed by the employer at that time are to be counted; and (b) a casual employee is not to be counted unless, at that time, the employee is a regular casual employee of the employer.",
                  "For the purpose of calculating the number of employees employed by the employer at a particular time, associated entities are taken to be one entity.",
                  "the employees that are to be counted include (subject to paragraph (2)(b)): (a) the employee who is being dismissed or whose employment is being terminated; and (b) any other employee of the employer who is also being dismissed or whose employment is also being terminated.",
                  "a national system employee of a national system employer is a regular casual employee at a particular time if, at that time: (a) the employee is a casual employee; and (b) the employee has been employed by the employer on a regular and systematic basis.",
                  "The following periods do not count as service: (a) any period of unauthorised absence; (b) any period of unpaid leave or unpaid authorised absence, other than:",
                  "An excluded period does not break a national system employee’s continuous service with his or her national system employer, but does not count towards the length of the employee’s continuous service.",
                  "is a period during which the employee is employed by the employer, but does not include: (i) any period of unauthorised absence; or (ii) any other period of a kind prescribed by the regulations; and",
                  "The base rate of pay of a national system employee is the rate of pay payable to the employee for his or her ordinary hours of work, but not including any of the following:",
                  "(b) loadings; (c) monetary allowances; (d) overtime or penalty rates; (e) any other separately identifiable amounts.",
                  "The full rate of pay of a national system employee is the rate of pay payable to the employee, including all the following:",
                  "This Part sets minimum standards that apply to the employment of employees which cannot be displaced",
                  "(b) terms that supplement the National Employment Standards; but only to the extent that the effect of those terms is not detrimental to an employee in any respect, when compared to the National Employment Standards."]},
    "fw_act_leave": {
        "url": "https://www.legislation.gov.au/C2009A00028/2026-07-07/2026-07-07/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Fair Work Act 2009 (Cth), Compilation No. 73 (7 July 2026), Volume 1: sections 16, 55, 86 to 94, 139", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 73 Compilation date: 7 July 2026",
                  "This Division applies to employees, other than casual employees.",
                  "For each year of service with an employer (other than periods of employment as a casual employee of the employer), an employee is entitled to: (a) 4 weeks of paid annual leave; or (b) 5 weeks of paid annual leave, if:",
                  "(i) a modern award applies to the employee and defines or describes the employee as a shiftworker for the purposes of the National Employment Standards;",
                  "An employee’s entitlement to paid annual leave accrues progressively during a year of service (other than periods of employment as a casual employee of the employer) according to the employee’s ordinary hours of work, and accumulates from year to year.",
                  "Paid annual leave may be taken for a period agreed between an employee and his or her employer.",
                  "The employer must not unreasonably refuse to agree to a request by the employee to take paid annual leave.",
                  "If, in accordance with this Division, an employee takes a period of paid annual leave, the employer must pay the employee at the employee’s base rate of pay for the employee’s ordinary hours of work in the period.",
                  "If, when the employment of an employee ends, the employee has a period of untaken paid annual leave, the employer must pay the employee the amount that would have been payable to the employee had the employee taken that period of leave.",
                  "paid annual leave must not be cashed out if the cashing out would result in the employee’s remaining accrued entitlement to paid annual leave being less than 4 weeks",
                  "the employee must be paid at least the full amount that would have been payable to the employee had the employee taken the leave that the employee has forgone",
                  "An employer and an award/agreement free employee may agree to the employee cashing out a particular amount of the employee’s accrued paid annual leave.",
                  "The employer and the employee must not agree to the employee cashing out an amount of paid annual leave if the agreement would result in the employee’s remaining accrued entitlement to paid annual leave being less than 4 weeks.",
                  "Each agreement to cash out a particular amount of paid annual leave must be a separate agreement in writing.",
                  "The base rate of pay of a national system employee is the rate of pay payable to the employee for his or her ordinary hours of work, but not including any of the following:",
                  "(b) loadings; (c) monetary allowances; (d) overtime or penalty rates; (e) any other separately identifiable amounts.",
                  "(h) leave, leave loadings and arrangements for taking leave;",
                  "(b) terms that supplement the National Employment Standards; but only to the extent that the effect of those terms is not detrimental to an employee in any respect, when compared to the National Employment Standards.",
                  "that provide for an employee to be paid for taking a period of paid annual leave or paid/personal carer’s leave at a rate of pay that is higher than the employee’s base rate of pay (which is the rate required by sections 90 and 99)",
                  "that increase the amount of paid annual leave to which an employee is entitled beyond the number of weeks that applies under section 87"]},
    "fw_act_casual": {
        "url": "https://www.legislation.gov.au/C2009A00028/2026-07-07/2026-07-07/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Fair Work Act 2009 (Cth), Compilation No. 73 (7 July 2026), Volume 1: sections 12, 15A, 23, 66A to 66MA, 86, 123", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 73 Compilation date: 7 July 2026",
                  "An employee is a casual employee of an employer only if: (a) the employment relationship is characterised by an absence of a firm advance commitment to continuing and indefinite work; and (b) the employee would be entitled to a casual loading or a specific rate of pay for casual employees under the terms of a fair work instrument if the employee were a casual employee, or the employee is entitled to such a loading or rate of pay under the contract of employment.",
                  "(a) on the basis of the real substance, practical reality and true nature of the employment relationship; and",
                  "(i) whether there is an inability of the employer to elect to offer, or not offer, work or an inability of the employee to elect to accept or reject work (and whether this occurs in practice);",
                  "(ii) whether, having regard to the nature of the employer’s enterprise, it is reasonably likely that there will be future availability of continuing work in that enterprise of the kind usually performed by the employee;",
                  "performing the same kind of work in the employer’s enterprise that is usually performed by the employee; (iv) whether there is a regular pattern of work for the employee.",
                  "A regular pattern of work does not of itself indicate a firm advance commitment to continuing and indefinite work.",
                  "the considerations referred to in paragraph (2)(c) must all be considered but no single consideration is determinative",
                  "A person who commences employment as a casual employee within the meaning of subsections (1) to (4) remains a casual employee of the employer until:",
                  "(d) the employee accepts an alternative offer of employment (other than as a casual employee) by the employer and commences work on that basis.",
                  "A casual employee may give an employer a written notification under this section if: (a) having regard to subsections 15A(1) to (4) and the employee’s current employment relationship with the employer, the employee believes that the employee no longer meets the requirements of those subsections; and",
                  "(i) is a small business employer at the time the notification is given—the employee has been employed by the employer for a period of at least 12 months beginning the day the employment started; or (ii) is not a small business employer at the time the notification is given—the employee has been employed by the employer for a period of at least 6 months beginning the day the employment started; and",
                  "(d) in the period of 6 months before the day the notification is given, the employee has not: (i) received a response from the employer under section 66AAC not accepting a previous notification made under this section;",
                  "An employer must give an employee a written response to a notification given under section 66AAB within 21 days after the notification is given to the employer.",
                  "Before giving a response under subsection (1), the employer must consult with the employee about the notification",
                  "(a) having regard to subsections 15A(1) to (4) and the employee’s current employment relationship with the employer, the employee still meets the requirements of those subsections; (b) there are fair and reasonable operational grounds for not accepting the notification; (c) accepting the notification would result in the employer not complying with a recruitment or selection process required by or under a law of the Commonwealth or a State or a Territory.",
                  "(a) substantial changes would be required to the way in which work in the employer’s enterprise is organised; (b) there would be significant impacts on the operation of the employer’s enterprise;",
                  "The day specified in the response for the purposes of subsection (1) must be the first day of the employee’s first full pay period that starts after the day the employer response is given, unless the employer and employee agree to another day.",
                  "An employer must not do any of the following in order to avoid any right or obligation under this Division: (a) reduce or vary an employee’s hours of work; (b) change the employee’s pattern of work; (c) terminate an employee’s employment.",
                  "(c) requires an employer to increase the hours of work of an employee who gives a notification",
                  "If discussions at the workplace level do not resolve the dispute, a party to the dispute may refer the dispute to the FWC.",
                  "This Division applies to employees, other than casual employees.",
                  "(b) an employee whose employment is terminated because of serious misconduct; (c) a casual employee;",
                  "A national system employer is a small business employer at a particular time if the employer employs fewer than 15 employees at that time.",
                  "a national system employee of a national system employer is a regular casual employee at a particular time if, at that time: (a) the employee is a casual employee; and (b) the employee has been employed by the employer on a regular and systematic basis.",
                  "(b) loadings; (c) monetary allowances; (d) overtime or penalty rates; (e) any other separately identifiable amounts."]},
    "fw_act_wages": {
        "url": "https://www.legislation.gov.au/C2009A00028/2026-07-07/2026-07-07/text/original/epub/OEBPS/document_2/document_2.html",
        "titolo": "Fair Work Act 2009 (Cth), Compilation No. 73 (7 July 2026), Volume 2: section 294", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 73 Compilation date: 7 July 2026",
                  "(c) must set the casual loading for award/agreement free employees.",
                  "(c) must require employers to pay, to award/agreement free employees who are casual employees, a casual loading that at least equals the casual loading for award/agreement free employees (as applied to the employees’ base rates of pay)."]},
    "fw_award_retail": {
        "url": "https://awards.fairwork.gov.au/MA000004.html",
        "titolo": "General Retail Industry Award 2020 [MA000004]: clauses 11.1, 28.3 and 38", "chi": "Fair Work Ombudsman (modern awards site)",
        "cerca": ["11.1 An employer must pay a casual employee for each hour worked a loading of 25% on top of the minimum hourly rate otherwise applicable under clause 17 — Minimum rates .",
                  "NOTE 1: The casual loading is payable instead of entitlements from which casuals are excluded by the terms of this award and the NES .",
                  "(a) During a period of paid annual leave an employer must pay an employee an additional payment in accordance with clause 28.3 for the employee’s ordinary hours of work in the period. (b) The additional payment is payable on leave accrued.",
                  "(c) For an employee other than a shiftworker the additional payment is the greater of: (i) 17.5% of the employee’s minimum hourly rate for all ordinary hours of work in the period; or (ii) The employee’s minimum hourly rate for all ordinary hours of work in the period inclusive of penalty rates as specified in clause 22 — Penalty rates .",
                  "NOTE: Redundancy pay is provided for in the NES . See sections 119–123 of the Act ."]},
    "fw_award_clerks": {
        "url": "https://awards.fairwork.gov.au/MA000002.html",
        "titolo": "Clerks—Private Sector Award 2020 [MA000002]: clauses 11.1 and 32.3", "chi": "Fair Work Ombudsman (modern awards site)",
        "cerca": ["11.1 An employer must pay a casual employee for each hour worked a loading of 25% on top of the minimum hourly rate otherwise applicable under clause 16 — Minimum rates .",
                  "NOTE: The casual loading is payable instead of other entitlements from which casuals are excluded by the terms of this award and the NES .",
                  "(c) For an employee who would have worked on day work only had they not been on leave, the additional payment is the greater of: (i) 17.5% of the minimum hourly rate for the employee’s ordinary hours of work in the period; or (ii) The minimum hourly rate for the employee’s ordinary hours of work in the period inclusive of weekend penalty rates"]},
    "fw_award_fastfood": {
        "url": "https://awards.fairwork.gov.au/MA000003.html",
        "titolo": "Fast Food Industry Award 2020 [MA000003]: clauses 11.2 and 22.2", "chi": "Fair Work Ombudsman (modern awards site)",
        "cerca": ["11.2 An employer must pay a casual employee for each ordinary hour worked: (a) the minimum hourly rate in clause 15 — Minimum rates for the classification in which they are employed; plus (b) a loading of 25% of the minimum hourly rate.",
                  "(c) The loading for a period of annual leave will be the greater of the following 2 amounts: (i) 17.5% of the employee’s minimum hourly rate for all ordinary hours the employee would have worked if they were not on leave during the period; or (ii) the relevant weekend penalty amounts payable to the employee for all ordinary hours they would have worked on a weekend if they were not on leave during the period."]},
    "fw_award_hospitality": {
        "url": "https://awards.fairwork.gov.au/MA000009.html",
        "titolo": "Hospitality Industry (General) Award 2020 [MA000009]: clauses 11.1 and 30.3", "chi": "Fair Work Ombudsman (modern awards site)",
        "cerca": ["11.1 An employer must pay a casual employee for each hour worked a loading of 25% in addition to the ordinary hourly rate.",
                  "An employer must pay an employee a loading of 17.5% on the amount payable to the employee under the NES for a period of paid annual leave, including a period of untaken paid annual leave when the employment of the employee ends."]},
    "fw_award_misc": {
        "url": "https://awards.fairwork.gov.au/MA000104.html",
        "titolo": "Miscellaneous Award 2020 [MA000104]: clauses 11.1 and 21.3", "chi": "Fair Work Ombudsman (modern awards site)",
        "cerca": ["(a) For each ordinary hour worked, a casual employee must be paid: (i) the minimum hourly rate in clause 15 — Minimum rates for the classification in which they are employed; and (ii) a loading of 25% of the minimum hourly rate. (b) The casual loading will not be paid for overtime hours worked.",
                  "When taking a period of paid annual leave an employee must be paid a loading of 17.5% in addition to the payment required by the NES or the ordinary pay they would have received for the period of the leave, whichever is the greater.",
                  "Where an employee is receiving over-award payments such that the employee’s base rate of pay is higher than the rate specified under this award, the employee is entitled to receive the higher rate while on a period of paid annual leave"]},
    "fw_award_manufacturing": {
        "url": "https://awards.fairwork.gov.au/MA000010.html",
        "titolo": "Manufacturing and Associated Industries and Occupations Award 2020 [MA000010]: clauses 11.1, 46 and 48", "chi": "Fair Work Ombudsman (modern awards site)",
        "cerca": ["(a) For working ordinary time, a casual employee must be paid: (i) the ordinary hourly rate for the work being performed; plus (ii) a loading of 25% of the ordinary hourly rate.",
                  "48.1 Employees engaged in the technical field are entitled to a casual loading of 17.5% and, in addition, are entitled to annual leave and annual leave loading on a pro rata basis, provided that a casual loading of 25% may apply instead of these entitlements.",
                  "Clause 46.4 supplements the NES by providing redundancy pay for some employees of a small business employer.",
                  "(a) Clause 46.4 applies to a furnishing employee of a small business employer except for:"]},
    "fw_ato_redundancy": {
        "url": "https://www.ato.gov.au/individuals-and-families/jobs-and-employment-types/working-as-an-employee/leaving-your-job/redundancy-payments",
        "titolo": "Redundancy payments", "chi": "Australian Taxation Office", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server, so we print no tax figure for redundancy payments"},
    "fw_fwo": {
        "url": "https://www.fairwork.gov.au/", "titolo": "Fair Work Ombudsman", "chi": "Fair Work Ombudsman", "cerca": [],
        "non_letta": True, "motivo": "closes the connection to our server without answering; its modern awards site, a separate address, answers and is the one we quote"},
    "fw_fwc": {
        "url": "https://www.fwc.gov.au/", "titolo": "Fair Work Commission", "chi": "Fair Work Commission", "cerca": [],
        "non_letta": True, "motivo": "answers 403 to our server; the national minimum wage order and its casual loading for award-free employees are published there and are not quoted here"},
    # ---------------------------------------------------------------- National minimum wage, Parental Leave Pay (14/12/2026)
    # Pagine /minimum-wage/ e /parental-leave-pay/. Il national minimum wage order è della Fair Work Commission (fwc.gov.au, 403: non letto,
    # non aggirato): le due cifre vengono da business.gov.au (sito del governo australiano per le imprese, 200), che le scrive in due pagine;
    # le regole dal Fair Work Act 2009 (Compilation No. 73) e dal Paid Parental Leave Act 2010 (Compilation No. 50, 27 novembre 2026, l'ultima
    # nell'elenco delle versioni su legislation.gov.au il 14/12/2026). servicesaustralia.gov.au e dss.gov.au chiudono la connessione (esito
    # scritto nel mandato del 14/12/2026): «non_richiesta» = raccolta/fonti.py non manda nemmeno la richiesta, la fonte resta non letta.
    "mw_bga_pay": {
        "url": "https://business.gov.au/people/employees/employees-pay-leave-and-entitlements",
        "titolo": "Employees' pay, leave and entitlements", "chi": "business.gov.au (Australian Government)",
        "cerca": ["The national minimum wage is $1004.90 per week (for a 38-hour week) or $26.44 per hour. This is the least you can pay employees.",
                  "However, an award covers most employees. Awards set minimum wages for different industries and types of work.",
                  "Some employees have special minimum wages in an award, like juniors (people under 21 years old) or apprentices and trainees",
                  "Employees with reduced capacity for work because of a disability may receive a percentage of a full wage."]},
    "mw_bga_news": {
        "url": "https://business.gov.au/news/changes-for-businesses-from-1-july-2026",
        "titolo": "Changes for businesses from 1 July 2026 (news, published 9 June 2026)", "chi": "business.gov.au (Australian Government)",
        "cerca": ["Published: 9 June 2026",
                  "From 1 July 2026, the National Minimum Wage will increase by 4.75%. This means the new National Minimum Wage will be $26.44 per hour, or $1,005 per week.",
                  "This increase will apply from the first full pay period starting on or after 1 July 2026. This means if your weekly pay period starts on Thursday, the new rates will apply from Thursday, 2 July 2026.",
                  "Paid Parental Leave will increase to 26 weeks from 1 July 2026, giving families more time and financial support.",
                  "While the payments are government-funded, employers will need to manage longer periods of employee leave."]},
    "mw_act": {
        "url": "https://www.legislation.gov.au/C2009A00028/2026-07-07/2026-07-07/text/original/epub/OEBPS/document_2/document_2.html",
        "titolo": "Fair Work Act 2009 (Cth), Compilation No. 73 (7 July 2026), Volume 2: sections 284 to 287 and 293 to 295", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 73 Compilation date: 7 July 2026",
                  "(1) The FWC must establish and maintain a safety net of fair minimum wages, taking into account:",
                  "Modern award minimum wages are the rates of minimum wages in modern awards, including: (a) wage rates for junior employees, employees to whom training arrangements apply and employees with a disability; and (b) casual loadings; and (c) piece rates.",
                  "(1) The FWC must conduct and complete an annual wage review in each financial year.",
                  "(2) In an annual wage review, the FWC: (a) must review: (i) modern award minimum wages; and (ii) the national minimum wage order; and (b) may make one or more determinations varying modern awards to set, vary or revoke modern award minimum wages; and (c) must make a national minimum wage order.",
                  "(1) A national minimum wage order that is made in an annual wage review comes into operation on 1 July in the next financial year (the year of operation ).",
                  "(2) The national minimum wage or the casual loading for award/agreement free employees set by the order must be the same for all employees, unless:",
                  "(5) The order takes effect in relation to a particular employee from the start of the employee’s first full pay period that starts on or after 1 July in the year of operation.",
                  "An employer must not contravene a term of a national minimum wage order.",
                  "(1) A national minimum wage order: (a) must set the national minimum wage; and (b) must set special national minimum wages for all award/agreement free employees in the following classes: (i) junior employees; (ii) employees to whom training arrangements apply; (iii) employees with a disability; and (c) must set the casual loading for award/agreement free employees.",
                  "(a) must require employers to pay employees to whom the national minimum wage applies a base rate of pay that at least equals the national minimum wage;",
                  "(c) must require employers to pay, to award/agreement free employees who are casual employees, a casual loading that at least equals the casual loading for award/agreement free employees (as applied to the employees’ base rates of pay).",
                  "(3) The national minimum wage applies to all award/agreement free employees who are not: (a) junior employees; or (b) employees to whom training arrangements apply; or (c) employees with a disability.",
                  "(a) the national minimum wage, and the special national minimum wages, set by the order must be expressed in a way that produces a monetary amount per hour; and (b) the casual loading for award/agreement free employees must be expressed as a percentage."]},
    # conferma (14/12/2026, dopo la revisione): le stesse due cifre sono la riga C13 / V2 del Manufacturing Award consolidato al 1° luglio 2026
    # (stesso indirizzo di fw_award_manufacturing). È un riscontro delle cifre, non la prova che l'order sia legato a quella classificazione.
    "mw_award_c13": {
        "url": "https://awards.fairwork.gov.au/MA000010.html",
        "titolo": "Manufacturing and Associated Industries and Occupations Award 2020 [MA000010], consolidated to 1 July 2026: clause 20, minimum rates", "chi": "Fair Work Ombudsman (modern awards site)",
        "cerca": ["This Fair Work Commission consolidated modern award incorporates all amendments up to and including 1 July 2026",
                  "Classification level Minimum weekly rate (full-time employee) Minimum hourly rate $ $ C14 / V1 978.10 25.74 C13 / V2 1004.90 26.44"]},
    "plp_act": {
        "url": "https://www.legislation.gov.au/C2010A00104/2026-11-27/2026-11-27/text/original/epub/OEBPS/document_1/document_1.html",
        "titolo": "Paid Parental Leave Act 2010 (Cth), Compilation No. 50 (27 November 2026)", "chi": "Federal Register of Legislation",
        "cerca": ["Compilation No. 50 Compilation date: 27 November 2026",
                  "The financial support provided by this Act is intended to complement and supplement existing entitlements to paid or unpaid leave in connection with the birth or adoption of a child.",
                  "Parental leave pay is paid in instalments at the daily national minimum wage amount for a day that is a flexible PPL day for the child and for which parental leave pay is payable to the person.",
                  "Parental leave pay is paid by either the person’s employer (if it is for at least 40 consecutive flexible PPL days for a child that are week days) or the Secretary.",
                  "the Secretary is required to do that if an employer determination is never made for the person (e.g. the person is a contractor and so does not have an employer)",
                  "week day means a day that is not a Saturday or a Sunday.",
                  "A day is a flexible PPL day for a child if the day occurs in the period that: (a) starts on the day the child is born; and (b) ends on the day before the child’s second birthday.",
                  "To satisfy the income test, the person’s income for a particular income year must not be more than either the individual PPL income limit (which is $150,000 until 30 June 2021 and then indexed) or the family PPL income limit (which is $350,000 until 30 June 2024 and then indexed). If the person has a partner, their partner’s income is also counted towards the family PPL income limit.",
                  "(c) on that day the person is performing no more than one hour of paid work;",
                  "(1) For the purposes of subsections 31AB(2), (4) and (5), the number of flexible PPL days for a child is: (a) for a child born before 1 July 2024—100 flexible PPL days for the child; or (b) for a child born between 1 July 2024 and 30 June 2025—110 flexible PPL days for the child; or (c) for a child born between 1 July 2025 and 30 June 2026—120 flexible PPL days for the child; or (d) for a child born on or after 1 July 2026—130 flexible PPL days for the child.",
                  "(2) For the purposes of subsections 31AB(3) and (6), the number of flexible PPL days for a child is: (a) for a child born before 1 July 2024—90 flexible PPL days for the child; or (b) for a child born between 1 July 2024 and 30 June 2025—100 flexible PPL days for the child; or (c) for a child born between 1 July 2025 and 30 June 2026—105 flexible PPL days for the child; or (d) for a child born on or after 1 July 2026—110 flexible PPL days for the child.",
                  "The difference between the number of days specified in this subsection and the number of days specified in subsection (2) is reserved for other claimants (see section 31AB).",
                  "Step 4. Work out whether there is a period (a qualifying period ) of 295 consecutive days in the work test period that are days: (a) on which the person has performed qualifying work; or (b) that fall within a permissible break. Step 5. If the person has performed at least 330 hours of qualifying work in a qualifying period, the person satisfies the work test .",
                  "the amount of the individual PPL income limit and the amount of the family PPL income limit are to be indexed under this Subdivision on 1 July each year (the indexation day ).",
                  "(2) If the instalment is to be paid by the person’s employer and there is a regular period for which the person would usually be paid in relation to the person’s performance of work: (a) the person’s instalment period is each such regular period; and (b) the payday for the instalment is the day on which the person would usually be paid in relation to the person’s performance of work for the instalment period to which the instalment relates.",
                  "(1) The amount of an instalment payable to a person is the sum of the daily national minimum wage amounts for each day, during the instalment period to which the instalment relates, that is: (a) a flexible PPL day for a child of the person; and (b) a day for which parental leave pay is payable to the person.",
                  "(2) The daily national minimum wage amount for a day is 7.6 times the amount of the national minimum wage (when expressed as a monetary amount per hour) set by a national minimum wage order that is in operation on that day (whether or not the order has also taken effect on that day).",
                  "An employer or the Secretary (the payer ) may deduct an amount from an instalment that is payable to a person if the payer is required to withhold the amount under section 12 - 110 in Schedule 1 to the Taxation Administration Act 1953 .",
                  "(1) An employer must pay an instalment to a person on the payday for the instalment if: (a) the instalment is payable to the person; and (b) an employer determination is in force for the employer and the person on a day during the instalment period to which the instalment relates; and (c) as at the payroll cut - off for the instalment, the employer has been paid enough to fund the instalment.",
                  "An employer must, before the end of the next working day after paying an instalment to a person, give the person the information prescribed by the PPL rules in the form (if any) prescribed by the PPL rules.",
                  "(1) An employer must make, and keep for 7 years, records of the kind prescribed by the PPL rules in relation to each person for whom an employer determination for the employer comes into force.",
                  "(f) the person performs more than one hour of paid work for the employer at any time during the person’s continuous flexible period for the child; (g) the person ceases to be employed by the employer before the end of the person’s continuous flexible period for the child;",
                  "(b) instalments are likely, if the determination is made under this section, to be payable by the employer to the person for at least 40 consecutive flexible PPL days that are week days; and (c) the person has, or will have, been employed by the employer for at least 12 months immediately before:",
                  "(d) the person has a continuous flexible period for the child and is likely to be an Australian - based employee of the employer during that period;",
                  "(e) the employer has an ABN;",
                  "(3A) The Secretary must not make an employer determination for a person and the person’s employer if the person is receiving an income support payment.",
                  "Within 14 days after the date of the notice given under section 102, the employer must do one of the following: (a) give the Secretary a written notice (the acceptance notice ) that complies with section 104; (b) apply for a review of the employer determination under Part 5 - 1 or 5 - 2.",
                  "(1) The acceptance notice must contain a declaration to the effect that the employer accepts the employer’s obligation to pay instalments to the person.",
                  "(1) An employer may elect to pay instalments to one or more employees of the employer by giving the Secretary a notice in accordance with subsections (2) and (3).",
                  "The Commissioner of Taxation works out the amount of the PPL superannuation contribution on the basis of the sum of all PPL funding amounts and instalments paid for the person during the income year multiplied by the SG charge percentage.",
                  "An interest component is then added to the amount of the contribution to account for the PPL superannuation contribution being paid at a later time than the PPL funding amounts or instalments.",
                  "The Commissioner of Taxation generally pays a PPL superannuation contribution (and any underpaid amounts) for a person to the trustee of a complying superannuation fund for crediting to an account of the person within that fund."]},
    "plp_sa": {
        "url": "https://www.servicesaustralia.gov.au/parental-leave-pay", "titolo": "Parental Leave Pay", "chi": "Services Australia", "cerca": [],
        "non_letta": True, "non_richiesta": True,
        "motivo": "closes the connection to our server without answering; the current indexed income limits and the claim steps are published there and are not quoted here"},
    "plp_dss": {
        "url": "https://www.dss.gov.au/", "titolo": "Department of Social Services", "chi": "Department of Social Services", "cerca": [],
        "non_letta": True, "non_richiesta": True,
        "motivo": "closes the connection to our server without answering; the department administers the Paid Parental Leave Act, which we read on the Federal Register of Legislation instead"},
}

RE_AGG = re.compile(r"(Last updated(?: on)?:?\s*[0-9]{1,2}[ /][A-Za-z0-9]+[ /][0-9]{4}|Updated:\s*[0-9]{1,2} [A-Za-z]+ [0-9]{4}|Last published on:\s*[0-9/]+)")


def normalizza(t):
    t = html.unescape(t).replace(" ", " ").replace("​", "").replace("‑", "-")
    return re.sub(r"\s+", " ", t).strip()


def testo_html(b):
    t = b.decode("utf-8", errors="replace")
    t = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return normalizza(t)


def testo_pdf(b):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(b)
        f.flush()
        r = subprocess.run(["pdftotext", "-raw", f.name, "-"], capture_output=True, text=True)
    return normalizza(r.stdout)


def leggi(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-AU,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read() if hasattr(e, "read") else b""
    except Exception as e:  # noqa: BLE001
        return 0, str(e).encode()


def testo_di(f, corpo):
    tipo = f.get("tipo", "html")
    if tipo == "pdf" or corpo[:5] == b"%PDF-":
        return testo_pdf(corpo)
    if tipo in ("csv", "testo"):
        return normalizza(corpo.decode("utf-8", errors="replace"))
    if tipo == "img":
        return ""
    return testo_html(corpo)


def controlla(fid, f):
    if f.get("non_richiesta"):  # 14/12/2026: fonte che non si legge e a cui non si manda nemmeno la richiesta (esito già noto)
        return {"http": None, "letto_il": date.today().isoformat(), "motivo": f["motivo"], "non_richiesta": True}
    codice, corpo = leggi(f["url"])
    es = {"http": codice, "letto_il": date.today().isoformat()}
    if f.get("non_letta"):
        es["motivo"] = f["motivo"]
        return es
    if codice != 200:
        es["motivo"] = f"HTTP {codice}"
        return es
    t = testo_di(f, corpo)
    es["sha256"] = hashlib.sha256(t.encode("utf-8") if t else corpo).hexdigest()
    es["byte"] = len(corpo)
    m = RE_AGG.search(t) if t else None
    if m:
        es["aggiornata"] = m.group(1)
    es["trovate"] = {c: normalizza(c) in t for c in f.get("cerca", [])}
    return es


def main(ids):
    vecchio = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {"fonti": {}}
    esiti = vecchio.get("fonti", {})
    for fid, f in FONTI.items():
        if ids and fid not in ids:
            continue
        es = controlla(fid, f)
        prima = esiti.get(fid) or {}
        fallita = not f.get("non_letta") and (es["http"] != 200 or (es.get("byte") or 0) < 5000)
        if fallita and prima.get("http") == 200 and (prima.get("byte") or 0) >= 5000:
            # 10/12/2026: una lettura fallita (errore di rete, 403, pagina quasi vuota) non cancella l'ultima lettura buona
            es = dict(prima, ultimo_tentativo_fallito=es["letto_il"],
                      ultimo_errore=es.get("motivo") or f"HTTP {es['http']}, {es.get('byte')} byte")
        esiti[fid] = es
        mancano = [c for c, ok in es.get("trovate", {}).items() if not ok]
        print(f"{fid:24} {es['http']} {es.get('aggiornata', '')} {'MANCANO: ' + str(mancano) if mancano else ''}")
        time.sleep(0.4)
    esiti = {k: v for k, v in esiti.items() if k in FONTI}
    out = {"_nota": "scritto da raccolta/fonti.py: non modificare a mano", "definizioni": FONTI, "fonti": esiti}
    FILE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
