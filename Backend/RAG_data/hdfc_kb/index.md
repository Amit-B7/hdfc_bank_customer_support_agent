# Knowledge base index

Demo knowledge base for a voice agent that answers questions about HDFC Bank. It is not an official HDFC Bank product.

Last updated: 2026-12-28. 167 topic files, 1997 chunks.

## Other files

| File | Purpose |
|---|---|
| `README.md` | How to load, use, test and update this knowledge base |
| `chunk.py` | Splits the topic files into `chunks.jsonl`. Run `python chunk.py --check` after any edit. |
| `chunks.jsonl` | The chunks to load into the vector store |
| `eval_questions.jsonl` | Test questions with the expected source and answer |
| `gaps.md` | Facts that could not be confirmed, and conflicts between sources |
| `agent_rules.md` | Rules for the voice agent. Load them as standing instructions, not as chunks. |

## Topic files

### 1. Accounts

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [How to close an HDFC Bank account - form, charges, linked products and payout](01_accounts/account_closure.md) | `accounts.account_closure` | partially verified | 5 |
| [Changing your HDFC Bank account type, converting a minor account, or moving to another branch](01_accounts/account_conversion.md) | `accounts.account_conversion` | partially verified | 5 |
| [How to open an HDFC Bank account online or at a branch](01_accounts/account_opening.md) | `accounts.account_opening` | partially verified | 5 |
| [HDFC Bank current accounts - who needs one, documents and how to open](01_accounts/current_accounts_overview.md) | `accounts.current_accounts_overview` | partially verified | 5 |
| [HDFC Bank current account variants - balance, charges, cash and cheque limits](01_accounts/current_accounts_variants.md) | `accounts.current_accounts_variants` | partially verified | 5 |
| [HDFC Bank dormant accounts - why they stop working and how to reactivate](01_accounts/dormant_accounts.md) | `accounts.dormant_accounts` | verified | 5 |
| [HDFC Bank joint accounts and minor accounts - who can operate, adding or removing a holder](01_accounts/joint_accounts.md) | `accounts.joint_accounts` | partially verified | 5 |
| [HDFC Bank savings account charges - low balance, cash, ATM, cheque and service fees](01_accounts/minimum_balance_and_charges.md) | `accounts.minimum_balance_and_charges` | verified | 6 |
| [Adding or changing a nominee on an HDFC Bank account](01_accounts/nomination.md) | `accounts.nomination` | partially verified | 5 |
| [HDFC Bank salary accounts - types, zero balance rule, documents and job change](01_accounts/salary_accounts.md) | `accounts.salary_accounts` | partially verified | 5 |
| [HDFC Bank BSBDA zero balance savings account](01_accounts/savings_bsbda.md) | `accounts.savings_bsbda` | partially verified | 5 |
| [HDFC Bank DigiSave Youth Account](01_accounts/savings_digisave_youth.md) | `accounts.savings_digisave_youth` | verified | 5 |
| [HDFC Bank accounts for children - Kids Advantage and Super Kids](01_accounts/savings_kids_advantage.md) | `accounts.savings_kids_advantage` | partially verified | 5 |
| [HDFC Bank Savings Max Account, with Women and Senior Citizen versions](01_accounts/savings_max.md) | `accounts.savings_max` | partially verified | 5 |
| [Other HDFC Bank savings accounts - Speciale range, pension, farmers, freelancers, capital gains, government schemes, institutions](01_accounts/savings_other_variants.md) | `accounts.savings_other_variants` | partially verified | 6 |
| [HDFC Bank savings accounts - types, balance needed and interest rate](01_accounts/savings_overview.md) | `accounts.savings_overview` | verified | 5 |
| [HDFC Bank Regular Savings Account](01_accounts/savings_regular.md) | `accounts.savings_regular` | partially verified | 5 |
| [HDFC Bank Senior Citizen's Savings Account and Speciale Senior Citizen Account](01_accounts/savings_senior_citizen.md) | `accounts.savings_senior_citizen` | partially verified | 5 |
| [HDFC Bank Women's Savings Account](01_accounts/savings_women.md) | `accounts.savings_women` | partially verified | 5 |

### 2. KYC

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [Aadhaar and an HDFC Bank account - seeding for DBT, e-KYC and safety](02_kyc/aadhaar.md) | `kyc.aadhaar` | partially verified | 7 |
| [HDFC Bank KYC documents - accepted identity and address proof, PAN, NRI and business lists](02_kyc/kyc_documents.md) | `kyc.kyc_documents` | partially verified | 7 |
| [PAN on an HDFC Bank account - updating it, when it is needed, and Form 97](02_kyc/pan.md) | `kyc.pan` | partially verified | 7 |
| [HDFC Bank re-KYC - how to update or confirm KYC when the bank asks](02_kyc/re_kyc.md) | `kyc.re_kyc` | partially verified | 7 |
| [Changing the mobile number, email ID or address on an HDFC Bank account](02_kyc/update_contact_details.md) | `kyc.update_contact_details` | partially verified | 7 |
| [HDFC Bank Video KYC - who can use it, what to keep ready, the call, link validity and problems](02_kyc/video_kyc.md) | `kyc.video_kyc` | partially verified | 7 |

### 3. Debit cards

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank debit card activation and PIN - first use, setting, changing and resetting the PIN](03_debit_cards/activation_and_pin.md) | `debit_cards.activation_and_pin` | partially verified | 7 |
| [HDFC Bank debit card blocking - lost, stolen or misused card, permanent block and pausing use](03_debit_cards/blocking.md) | `debit_cards.blocking` | partially verified | 7 |
| [HDFC Bank debit card fees - annual, replacement, PIN, ATM and foreign currency charges](03_debit_cards/fees.md) | `debit_cards.fees` | partially verified | 7 |
| [HDFC Bank debit card international use - switching on, charges abroad, ATM withdrawals and tax](03_debit_cards/international_use.md) | `debit_cards.international_use` | partially verified | 7 |
| [HDFC Bank debit card limits and controls - ATM, shopping, online, contactless and saved cards](03_debit_cards/limits_and_controls.md) | `debit_cards.limits_and_controls` | partially verified | 7 |
| [HDFC Bank debit card replacement - lost, damaged, expired and upgraded cards](03_debit_cards/replacement.md) | `debit_cards.replacement` | partially verified | 7 |
| [HDFC Bank business, GIGA, NRE, NRO and other special debit cards - eligibility, limits, fees and benefits](03_debit_cards/variants_business_nri.md) | `debit_cards.variants_business_nri` | partially verified | 7 |
| [HDFC Bank personal debit cards - who each card is for, benefits, limits and fees](03_debit_cards/variants_personal.md) | `debit_cards.variants_personal` | partially verified | 7 |

### 4. Credit cards

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank credit card - activation, PIN, card controls and blocking](04_credit_cards/activation_pin_controls.md) | `credit_cards.activation_pin_controls` | partially verified | 6 |
| [HDFC Bank credit card - add-on cards for family members](04_credit_cards/add_on_cards.md) | `credit_cards.add_on_cards` | partially verified | 6 |
| [HDFC Bank credit card - statement, billing cycle and paying the bill](04_credit_cards/billing_and_payments.md) | `credit_cards.billing_and_payments` | partially verified | 6 |
| [HDFC Bank credit cards - comparison of fees, rewards, lounges and who can apply](04_credit_cards/card_comparison.md) | `credit_cards.card_comparison` | partially verified | 6 |
| [HDFC Bank BizBlack Metal Edition Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/bizblack_metal.md) | `credit_cards.cards.bizblack_metal` | partially verified | 4 |
| [HDFC Bank BizFirst Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/bizfirst.md) | `credit_cards.cards.bizfirst` | partially verified | 3 |
| [HDFC Bank BizGrow Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/bizgrow.md) | `credit_cards.cards.bizgrow` | partially verified | 3 |
| [HDFC Bank BizPower Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/bizpower.md) | `credit_cards.cards.bizpower` | partially verified | 4 |
| [HDFC Bank Corporate Credit Cards (Corporate Platinum, Corporate Premium, Purchase) - eligibility, fees, rewards and benefits](04_credit_cards/cards/corporate_cards.md) | `credit_cards.cards.corporate_cards` | partially verified | 3 |
| [HDFC Bank Diners Club Black Metal Edition Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/diners_club_black_metal.md) | `credit_cards.cards.diners_club_black_metal` | partially verified | 4 |
| [HDFC Bank Diners Club Privilege Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/diners_club_privilege.md) | `credit_cards.cards.diners_club_privilege` | partially verified | 4 |
| [HDFC Bank Freedom Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/freedom.md) | `credit_cards.cards.freedom` | partially verified | 3 |
| [HDFC Bank GIGA Business Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/giga_business.md) | `credit_cards.cards.giga_business` | partially verified | 3 |
| [HDFC Bank Harley-Davidson Diners Club Credit Card - fees, rewards and benefits](04_credit_cards/cards/harley_davidson_diners_club.md) | `credit_cards.cards.harley_davidson_diners_club` | partially verified | 3 |
| [HDFC Bank IndianOil Credit Card - fees, rewards and benefits](04_credit_cards/cards/indianoil.md) | `credit_cards.cards.indianoil` | partially verified | 4 |
| [HDFC Bank Infinia Metal Edition Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/infinia_metal.md) | `credit_cards.cards.infinia_metal` | partially verified | 4 |
| [HDFC Bank IRCTC Credit Card - fees, rewards and benefits](04_credit_cards/cards/irctc.md) | `credit_cards.cards.irctc` | partially verified | 4 |
| [HDFC Bank Marriott Bonvoy Credit Card - fees, rewards and benefits](04_credit_cards/cards/marriott_bonvoy.md) | `credit_cards.cards.marriott_bonvoy` | partially verified | 4 |
| [HDFC Bank Micro Enterprise Business Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/micro_enterprise.md) | `credit_cards.cards.micro_enterprise` | partially verified | 3 |
| [HDFC Bank Millennia Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/millennia.md) | `credit_cards.cards.millennia` | partially verified | 4 |
| [HDFC Bank MoneyBack+ Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/moneyback_plus.md) | `credit_cards.cards.moneyback_plus` | partially verified | 4 |
| [HDFC Bank PhonePe Ultimo Credit Card - fees, rewards and benefits](04_credit_cards/cards/phonepe_ultimo.md) | `credit_cards.cards.phonepe_ultimo` | partially verified | 4 |
| [HDFC Bank PhonePe Uno Credit Card - fees, rewards and benefits](04_credit_cards/cards/phonepe_uno.md) | `credit_cards.cards.phonepe_uno` | partially verified | 4 |
| [HDFC Bank PIXEL Go Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/pixel_go.md) | `credit_cards.cards.pixel_go` | partially verified | 3 |
| [HDFC Bank PIXEL Play Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/pixel_play.md) | `credit_cards.cards.pixel_play` | partially verified | 4 |
| [HDFC Bank Regalia Gold Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/regalia_gold.md) | `credit_cards.cards.regalia_gold` | partially verified | 4 |
| [HDFC Bank Shoppers Stop Credit Card - fees, rewards and benefits](04_credit_cards/cards/shoppers_stop.md) | `credit_cards.cards.shoppers_stop` | partially verified | 3 |
| [HDFC Bank Shoppers Stop Black Credit Card - fees, rewards and benefits](04_credit_cards/cards/shoppers_stop_black.md) | `credit_cards.cards.shoppers_stop_black` | partially verified | 3 |
| [HDFC Bank Swiggy Credit Card (original) - fees, rewards and benefits](04_credit_cards/cards/swiggy.md) | `credit_cards.cards.swiggy` | partially verified | 4 |
| [HDFC Bank Swiggy BLCK Credit Card - fees, rewards and benefits](04_credit_cards/cards/swiggy_blck.md) | `credit_cards.cards.swiggy_blck` | verified | 3 |
| [HDFC Bank Swiggy Ornge Credit Card - fees, rewards and benefits](04_credit_cards/cards/swiggy_ornge.md) | `credit_cards.cards.swiggy_ornge` | partially verified | 3 |
| [HDFC Bank Tata Neu Infinity Credit Card - fees, rewards and benefits](04_credit_cards/cards/tata_neu_infinity.md) | `credit_cards.cards.tata_neu_infinity` | partially verified | 4 |
| [HDFC Bank Tata Neu Plus Credit Card - fees, rewards and benefits](04_credit_cards/cards/tata_neu_plus.md) | `credit_cards.cards.tata_neu_plus` | partially verified | 4 |
| [HDFC Bank UPI RuPay Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/upi_rupay.md) | `credit_cards.cards.upi_rupay` | partially verified | 4 |
| [HDFC Bank UPI RuPay Biz Credit Card - eligibility, fees, rewards and benefits](04_credit_cards/cards/upi_rupay_biz.md) | `credit_cards.cards.upi_rupay_biz` | partially verified | 3 |
| [HDFC Bank credit card - closing a card, dues and timelines](04_credit_cards/closure.md) | `credit_cards.closure` | verified | 6 |
| [HDFC Bank credit card - credit limit, cash limit and over-limit use](04_credit_cards/credit_limit_changes.md) | `credit_cards.credit_limit_changes` | partially verified | 5 |
| [HDFC Bank credit card - eligibility, documents, applying and tracking](04_credit_cards/eligibility_and_application.md) | `credit_cards.eligibility_and_application` | partially verified | 5 |
| [HDFC Bank credit card - SmartEMI, Insta Loan and Jumbo Loan](04_credit_cards/emi_and_loan_on_card.md) | `credit_cards.emi_and_loan_on_card` | partially verified | 6 |
| [HDFC Bank credit card - fees and charges on using the card](04_credit_cards/fees_and_charges.md) | `credit_cards.fees_and_charges` | partially verified | 5 |
| [HDFC Bank credit card - interest, minimum amount due and late payment charges](04_credit_cards/interest_and_late_fees.md) | `credit_cards.interest_and_late_fees` | partially verified | 6 |
| [HDFC Bank credit card - reward points, validity and redemption](04_credit_cards/rewards_and_redemption.md) | `credit_cards.rewards_and_redemption` | partially verified | 6 |
| [HDFC Bank credit card - card upgrade and annual fee waiver](04_credit_cards/upgrade_and_fee_waiver.md) | `credit_cards.upgrade_and_fee_waiver` | partially verified | 6 |

### 5. Loans

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank Business Loan - unsecured business loan, overdraft and doctor loan](05_loans/business_loan.md) | `loans.business_loan` | partially verified | 6 |
| [HDFC Bank Car Loan - new, used and electric cars, and loan against car](05_loans/car_loan.md) | `loans.car_loan` | partially verified | 6 |
| [HDFC Bank Education Loan - amount, rate, moratorium, collateral and fees](05_loans/education_loan.md) | `loans.education_loan` | partially verified | 6 |
| [HDFC Bank Loan EMI - due dates, late EMI cost, rate changes, NPA and recovery agents](05_loans/emi_and_missed_payments.md) | `loans.emi_and_missed_payments` | partially verified | 6 |
| [HDFC Bank Gold Loan - rate, how much you can borrow, charges and getting gold back](05_loans/gold_loan.md) | `loans.gold_loan` | partially verified | 6 |
| [HDFC Bank Home Loan - eligibility, rate, documents, fees and disbursement](05_loans/home_loan.md) | `loans.home_loan` | partially verified | 6 |
| [HDFC Bank Home Loan Balance Transfer and Top-Up - rules, papers, rates and fees](05_loans/home_loan_transfer_and_top_up.md) | `loans.home_loan_transfer_and_top_up` | partially verified | 5 |
| [HDFC Bank Overdraft Against Fixed Deposit - limit, interest and how to use it](05_loans/loan_against_fd.md) | `loans.loan_against_fd` | partially verified | 6 |
| [HDFC Bank Loan Against Property - rate, amount, papers, fees and early closure](05_loans/loan_against_property.md) | `loans.loan_against_property` | partially verified | 6 |
| [HDFC Bank Loan Against Securities - shares, mutual funds, bonds and insurance policies](05_loans/loan_against_securities.md) | `loans.loan_against_securities` | partially verified | 6 |
| [HDFC Bank Personal Loan - eligibility, rate, fees, steps and top-up](05_loans/personal_loan.md) | `loans.personal_loan` | partially verified | 6 |
| [HDFC Bank Loan Prepayment and Foreclosure - charges for each loan and steps to close](05_loans/prepayment_and_foreclosure.md) | `loans.prepayment_and_foreclosure` | partially verified | 6 |
| [HDFC Bank Loan Servicing and NOC - statements, certificates, NOC and property papers](05_loans/servicing_and_noc.md) | `loans.servicing_and_noc` | partially verified | 6 |
| [HDFC Bank Two-Wheeler Loan - bikes, scooters, super bikes and top-up](05_loans/two_wheeler_loan.md) | `loans.two_wheeler_loan` | partially verified | 6 |

### 6. Deposits and investments

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank demat account - opening, charges from January 2026, nominee, closing and safety](06_deposits_investments/demat_account.md) | `deposits_investments.demat_account` | partially verified | 6 |
| [HDFC Bank FD interest rates - current rates by tenure, senior citizen rates and how interest is paid](06_deposits_investments/fd_interest_rates.md) | `deposits_investments.fd_interest_rates` | partially verified | 6 |
| [HDFC Bank FD premature withdrawal - penalty, how to break an FD online, and which FDs cannot be closed](06_deposits_investments/fd_premature_withdrawal.md) | `deposits_investments.fd_premature_withdrawal` | partially verified | 6 |
| [HDFC Bank fixed deposit - who can open one, how to book it, renewal, nominee and overdraft](06_deposits_investments/fixed_deposit.md) | `deposits_investments.fixed_deposit` | partially verified | 6 |
| [HDFC Bank mutual funds - Investment Services Account, InvestNow, SIP, KYC status and charges](06_deposits_investments/mutual_funds.md) | `deposits_investments.mutual_funds` | partially verified | 6 |
| [HDFC Bank NPS account - joining, contributions, charges, exit rules and tax](06_deposits_investments/nps.md) | `deposits_investments.nps` | partially verified | 6 |
| [HDFC Bank PPF account - deposits, current interest rate, loan, withdrawal and extension](06_deposits_investments/ppf.md) | `deposits_investments.ppf` | partially verified | 6 |
| [HDFC Bank recurring deposit - monthly instalments, RD rates, missed instalments and early closure](06_deposits_investments/recurring_deposit.md) | `deposits_investments.recurring_deposit` | partially verified | 6 |
| [HDFC Bank SCSS account - age rules, ₹30 lakh limit, interest rate, early closure and tax](06_deposits_investments/senior_citizens_savings_scheme.md) | `deposits_investments.senior_citizens_savings_scheme` | partially verified | 7 |
| [HDFC Bank Sovereign Gold Bonds - whether new bonds are open, early redemption dates, interest and tax](06_deposits_investments/sovereign_gold_bonds.md) | `deposits_investments.sovereign_gold_bonds` | partially verified | 6 |
| [HDFC Bank Sukanya Samriddhi account - who can open it, deposits, interest rate and withdrawal](06_deposits_investments/sukanya_samriddhi.md) | `deposits_investments.sukanya_samriddhi` | partially verified | 6 |
| [HDFC Bank tax saver FD - 5-year lock-in, ₹1.5 lakh limit and the tax rule from April 2026](06_deposits_investments/tax_saver_fd.md) | `deposits_investments.tax_saver_fd` | partially verified | 6 |
| [HDFC Bank TDS on FD and RD interest - limits, rates, Form 121 and certificates from April 2026](06_deposits_investments/tds_on_deposits.md) | `deposits_investments.tds_on_deposits` | partially verified | 6 |

### 7. Insurance

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [Insurance claims, cancellation and complaints for HDFC Bank customers - free look, time limits, ombudsman](07_insurance/claims_and_cancellation.md) | `insurance.claims_and_cancellation` | partially verified | 7 |
| [Cyber insurance through HDFC Bank - cover for online fraud, limits and what to do first](07_insurance/cyber.md) | `insurance.cyber` | partially verified | 6 |
| [PMJJBY, PMSBY and Atal Pension Yojana at HDFC Bank - premium, age, cover and claims](07_insurance/government_schemes.md) | `insurance.government_schemes` | partially verified | 7 |
| [Health and accident insurance through HDFC Bank - plans, waiting periods and claims](07_insurance/health_and_accident.md) | `insurance.health_and_accident` | partially verified | 6 |
| [Home insurance through HDFC Bank - building and contents cover, limits and claims](07_insurance/home.md) | `insurance.home` | partially verified | 6 |
| [Life insurance through HDFC Bank - term, child and savings plans, rules and claims](07_insurance/life.md) | `insurance.life` | partially verified | 6 |
| [Motor insurance through HDFC Bank - car and bike cover, claims, renewal and transfer](07_insurance/motor.md) | `insurance.motor` | partially verified | 6 |
| [Insurance through HDFC Bank - the bank's role, partner insurers and paying premiums](07_insurance/overview_and_bank_role.md) | `insurance.overview_and_bank_role` | partially verified | 6 |
| [Travel insurance through HDFC Bank - plans, ages, cancellation and claims abroad](07_insurance/travel.md) | `insurance.travel` | verified | 6 |

### 8. Digital banking and payments

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank autopay and mandates - UPI AutoPay, e-NACH, standing instructions, limits and charges](08_digital_payments/autopay_and_mandates.md) | `digital_payments.autopay_and_mandates` | partially verified | 5 |
| [HDFC Bank bill payments - BillPay, SmartPay autopay, recharges and credit card bills](08_digital_payments/bill_payments.md) | `digital_payments.bill_payments` | partially verified | 6 |
| [HDFC Bank FASTag - buying, recharge, charges, annual pass, KYC and disputes](08_digital_payments/fastag.md) | `digital_payments.fastag` | partially verified | 6 |
| [IMPS from HDFC Bank - limits, charges, timing and failed transfers](08_digital_payments/imps.md) | `digital_payments.imps` | partially verified | 5 |
| [HDFC Bank App - setting up mobile banking, SIM verification, mPIN and limits](08_digital_payments/mobile_app.md) | `digital_payments.mobile_app` | verified | 6 |
| [NEFT from HDFC Bank - charges, limits, timing and failed transfers](08_digital_payments/neft.md) | `digital_payments.neft` | partially verified | 5 |
| [HDFC Bank NetBanking - registering, logging in and fixing login problems](08_digital_payments/netbanking_access.md) | `digital_payments.netbanking_access` | verified | 6 |
| [HDFC Bank NetBanking password - resetting a forgotten, expired or locked password](08_digital_payments/netbanking_password_reset.md) | `digital_payments.netbanking_password_reset` | partially verified | 6 |
| [HDFC Bank PayZapp - wallet KYC, limits, charges, refunds and safety](08_digital_payments/payzapp.md) | `digital_payments.payzapp` | partially verified | 6 |
| [RTGS from HDFC Bank - minimum amount, charges, timing and limits](08_digital_payments/rtgs.md) | `digital_payments.rtgs` | partially verified | 6 |
| [HDFC Bank SmartHub Vyapar - accepting payments, QR, Soundbox, charges and settlement](08_digital_payments/smarthub_vyapar.md) | `digital_payments.smarthub_vyapar` | partially verified | 6 |
| [UPI, IMPS, NEFT or RTGS from HDFC Bank - which one to use, limits and charges compared](08_digital_payments/transfer_modes_compared.md) | `digital_payments.transfer_modes_compared` | verified | 5 |
| [UPI with HDFC Bank - limits, UPI PIN, charges, failed payments and fraud](08_digital_payments/upi.md) | `digital_payments.upi` | partially verified | 6 |
| [HDFC Bank ChatBanking on WhatsApp - number, registration, services and safety](08_digital_payments/whatsapp_banking.md) | `digital_payments.whatsapp_banking` | verified | 5 |

### 9. Branch and other services

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank cash deposit and withdrawal - free limits, charges, PAN rule and daily limits](09_branch_services/cash_deposit_and_withdrawal.md) | `branch_services.cash_deposit_and_withdrawal` | partially verified | 6 |
| [HDFC Bank certificates - balance, interest, TDS, address and signature, with charges](09_branch_services/certificates.md) | `branch_services.certificates` | partially verified | 6 |
| [HDFC Bank cheque book - how to order one, delivery time and charges](09_branch_services/cheque_book.md) | `branch_services.cheque_book` | partially verified | 6 |
| [HDFC Bank cheque clearing time, Positive Pay and charges for a returned cheque](09_branch_services/cheque_clearing_and_returns.md) | `branch_services.cheque_clearing_and_returns` | partially verified | 6 |
| [HDFC Bank contact - customer care numbers, NRI numbers, email, WhatsApp and branch locator](09_branch_services/contact_and_branch_locator.md) | `branch_services.contact_and_branch_locator` | partially verified | 6 |
| [HDFC Bank currency exchange - buying and selling foreign notes, cash limits, GST and customs rules](09_branch_services/currency_exchange.md) | `branch_services.currency_exchange` | partially verified | 6 |
| [HDFC Bank demand draft - how to get one, charges, cancellation and lost drafts](09_branch_services/demand_drafts.md) | `branch_services.demand_drafts` | partially verified | 6 |
| [HDFC Bank doorstep banking - free home service for senior and differently abled customers, and for businesses](09_branch_services/doorstep_banking.md) | `branch_services.doorstep_banking` | partially verified | 5 |
| [HDFC Bank forex card - types, fees, reload, limits, lost card and emergency cash abroad](09_branch_services/forex_card.md) | `branch_services.forex_card` | partially verified | 6 |
| [HDFC Bank inward remittance - SWIFT code, charges, time and what the sender needs](09_branch_services/inward_remittance.md) | `branch_services.inward_remittance` | partially verified | 6 |
| [HDFC Bank safe deposit locker - rent, agreement, access, lost key and liability](09_branch_services/lockers.md) | `branch_services.lockers` | partially verified | 6 |
| [HDFC Bank NRI accounts - NRE and NRO differences, opening, balance, charges and returning to India](09_branch_services/nri_accounts.md) | `branch_services.nri_accounts` | partially verified | 6 |
| [HDFC Bank NRI deposits - NRE, NRO and FCNR rates, minimums, early closure and tax](09_branch_services/nri_deposits.md) | `branch_services.nri_deposits` | partially verified | 6 |
| [HDFC Bank outward remittance - RemitNow, limits, charges, TCS and Form 145](09_branch_services/outward_remittance.md) | `branch_services.outward_remittance` | partially verified | 6 |
| [HDFC Bank account statement and passbook - download, email statement, password and charges](09_branch_services/statements_and_passbook.md) | `branch_services.statements_and_passbook` | partially verified | 6 |
| [HDFC Bank stop payment - how to stop a cheque, charges and limits](09_branch_services/stop_payment.md) | `branch_services.stop_payment` | partially verified | 6 |

### 10. Security and fraud

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank customer liability rules - who bears the loss in an unauthorised transaction, before and after 1 January 2027](10_security_fraud/customer_liability_rules.md) | `security_fraud.customer_liability_rules` | partially verified | 6 |
| [HDFC Bank lost or stolen card - blocking a debit or credit card, and a lost phone](10_security_fraud/lost_or_stolen_card.md) | `security_fraud.lost_or_stolen_card` | partially verified | 5 |
| [HDFC Bank phishing and fake calls - how to tell a real HDFC Bank call or message, and what to do after a mistake](10_security_fraud/phishing_and_fake_calls.md) | `security_fraud.phishing_and_fake_calls` | partially verified | 6 |
| [HDFC Bank cyber fraud reporting - 1930 helpline, cybercrime.gov.in, Chakshu and the bank's complaint levels](10_security_fraud/reporting_cyber_fraud.md) | `security_fraud.reporting_cyber_fraud` | partially verified | 6 |
| [HDFC Bank SIM swap and remote access fraud - lost network, screen-sharing apps and fake APK files](10_security_fraud/sim_swap_and_remote_access.md) | `security_fraud.sim_swap_and_remote_access` | partially verified | 6 |
| [HDFC Bank unauthorised transactions - how to report a debit you did not make](10_security_fraud/unauthorised_transactions.md) | `security_fraud.unauthorised_transactions` | partially verified | 6 |
| [HDFC Bank UPI and QR code scams - money lost on UPI, fake collect requests and QR codes](10_security_fraud/upi_and_qr_scams.md) | `security_fraud.upi_and_qr_scams` | partially verified | 6 |
| [HDFC Bank fraud - what to do first when money, a card or a password is at risk](10_security_fraud/what_to_do_first.md) | `security_fraud.what_to_do_first` | verified | 6 |

### 11. Failed transactions, refunds and compensation

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank ATM cash not dispensed - money debited but no cash, or less cash than asked](11_failed_transactions/atm_cash_not_dispensed.md) | `failed_transactions.atm_cash_not_dispensed` | partially verified | 5 |
| [HDFC Bank chargeback - disputing a debit or credit card payment with a shop, time limits and documents](11_failed_transactions/chargebacks.md) | `failed_transactions.chargebacks` | partially verified | 5 |
| [HDFC Bank failed bank transfer - IMPS, NEFT or RTGS debited but not credited, wrong account and delay compensation](11_failed_transactions/failed_bank_transfers.md) | `failed_transactions.failed_bank_transfers` | partially verified | 6 |
| [HDFC Bank failed card payment - debit or credit card charged but the shop or website got no payment](11_failed_transactions/failed_card_payments.md) | `failed_transactions.failed_card_payments` | partially verified | 5 |
| [HDFC Bank failed UPI payment - money debited but not received, pending status, reversal time and compensation](11_failed_transactions/failed_upi.md) | `failed_transactions.failed_upi` | partially verified | 6 |
| [HDFC Bank refunds and reversals - failed payment reversals, shop refunds and credit card refunds](11_failed_transactions/refunds_and_reversals.md) | `failed_transactions.refunds_and_reversals` | partially verified | 5 |
| [HDFC Bank failed transaction time limits and compensation - RBI rules for ATM, UPI, IMPS, card, NACH, NEFT and RTGS](11_failed_transactions/turnaround_and_compensation.md) | `failed_transactions.turnaround_and_compensation` | partially verified | 6 |

### 12. Complaints

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank complaint escalation - the four levels](12_complaints/escalation_levels.md) | `complaints.escalation_levels` | partially verified | 6 |
| [HDFC Bank grievance officers and nodal officers - names, phone numbers and hours](12_complaints/grievance_officers.md) | `complaints.grievance_officers` | verified | 6 |
| [How to make a complaint to HDFC Bank](12_complaints/how_to_complain.md) | `complaints.how_to_complain` | partially verified | 6 |
| [Taking an HDFC Bank complaint to the RBI Ombudsman](12_complaints/rbi_ombudsman.md) | `complaints.rbi_ombudsman` | partially verified | 7 |

### 13. Policies

| Topic | ID | Status | FAQs |
|---|---|---|---|
| [HDFC Bank collections policy - rules for recovery calls, visits and repossession](13_policies/collections.md) | `policies.collections` | partially verified | 6 |
| [HDFC Bank Customer Compensation Policy - what the bank pays when it makes a mistake](13_policies/compensation.md) | `policies.compensation` | partially verified | 6 |
| [HDFC Bank claims after a death - accounts, deposits and lockers](13_policies/deceased_claims.md) | `policies.deceased_claims` | partially verified | 7 |
| [Deposit insurance on HDFC Bank accounts - the 5 lakh DICGC cover](13_policies/deposit_insurance.md) | `policies.deposit_insurance` | verified | 6 |
| [HDFC Bank Grievance Redressal Policy - what the bank promises on complaints](13_policies/grievance_redressal.md) | `policies.grievance_redressal` | partially verified | 5 |
| [HDFC Bank privacy policy - personal data, consent and marketing calls](13_policies/privacy.md) | `policies.privacy` | partially verified | 6 |
