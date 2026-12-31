---
id: failed_transactions.failed_bank_transfers
category: failed_transactions
product: Failed or delayed IMPS, NEFT and RTGS transfers
title: HDFC Bank failed bank transfer - IMPS, NEFT or RTGS debited but not credited, wrong account and delay compensation
source_urls:
  - "https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13807&Mode=0"
  - "https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/personal-banking/discover-products/our-corporate-commitment/customer-compensation-policy.pdf"
  - "https://www.rbi.org.in/Scripts/FAQView.aspx?Id=60"
  - "https://www.rbi.org.in/Scripts/FAQView.aspx?Id=65"
  - "https://www.hdfc.bank.in/neft/faqs"
  - "https://www.hdfc.bank.in/imps/faq"
  - "https://www.hdfc.bank.in/need-help/grievance-redressal"
  - "https://www.hdfc.bank.in/rtgs/faqs"
  - "https://v.hdfc.bank.in/htdocs/common/other/Unauthorized_Electronic_Banking/index.html"
  - "https://cybercrime.gov.in/home"
  - "https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/personal-banking/discover-products/accounts/saving-account/fees-and-charges/Consolidated-Savings-Account-Fees&Charges.pdf"
  - "https://www.hdfc.bank.in/rtgs"
  - "https://www.hdfc.bank.in/imps"
last_verified: 2026-12-28
status: partially_verified
---

# Failed IMPS, NEFT and RTGS transfers at HDFC Bank

## Summary

When a transfer from HDFC Bank cannot be credited to the receiver, the money is returned. The time and the compensation depend on the method.

| Method | Normal credit | Return if it cannot be credited | If the bank is late |
|---|---|---|---|
| IMPS | immediate | by the next calendar day (T+1) | ₹100 for each day |
| NEFT | within 2 hours after the batch is settled | within 2 business hours after the batch is completed, says HDFC Bank | interest at RBI's repo rate plus 2% |
| RTGS | within 30 minutes of the other bank getting the message | within 1 hour, or before the RTGS day ends if that is earlier | interest at RBI's repo rate plus 2% |

NEFT and RTGS are not in RBI's ₹100-a-day table. They have their own rule, which is interest for the time of the delay.

The compensation should be paid without a request. For IMPS, RBI's text says that the ₹100 a day belongs to the receiver when the delay was in crediting them. So do not promise it to the sender.

All these times are for transfers inside India.

Before anything else, make sure that this is not a fraud. If the caller did not make the transfer, or was tricked into it, connect to a human at once.

A transfer to a wrong but real account is a different problem. Banks credit by account number only, so that money does not return by itself.

Online, IMPS and NEFT work 24 hours a day. RTGS also does, except for HDFC Bank's break from 11:30 PM to 12:30 AM. One old answer on HDFC Bank's NEFT page still says 7 am to 7 pm. The same page also says 24x7, and RBI confirms it.

Source: S1, S2, S3, S4, S5, S6, S12

## Steps: trace a transfer that did not arrive

An HDFC Bank customer can find out where a transfer is with these steps:

1. **Check the status** in NetBanking or the app. Look for "successful", "pending" or "failed", and for a return entry in the account.
2. **Check the receiver's details** in the transfer: account number and IFSC.
3. **Give it the normal time.** NEFT moves in batches. HDFC Bank says that it usually takes 30 minutes to 4 hours.
4. **Ask the receiver** to check the account statement, not only the SMS.
5. **Contact HDFC Bank** if it is late. Keep these details ready:
   - IMPS: the reference number (RRN), date, amount, and the names of both banks
   - NEFT or RTGS: the UTR number, date, amount, and the receiver's name, account and IFSC
6. **Note the complaint number.**

The receiver can also ask their own bank to look for it with the UTR number.

If an IMPS transfer shows "pending" or "not available", HDFC Bank's FAQ asks the customer to wait for 2 days before calling. Its IMPS page also speaks of 5 days for system problems. RBI's limit for returning a failed IMPS is the next calendar day, and it is used here. After that day, the customer can complain and the ₹100 a day starts.

As general advice, do not repeat the transfer while the first one is pending.

If the bank does not solve it, the customer can go to the Grievance Redressal Officer on 1800 266 4060. After that comes the RBI Ombudsman, if there is no solution in 30 days.

Source: S1, S3, S5, S6, S7, S13

## Exceptions

HDFC Bank transfer problems that are not a simple failure:

- **Wrong account number.** The money is credited by account number alone, and the name is not used. If that account exists, the money is with another person. Connect to a representative right away with the UTR number. What the bank can do is NOT VERIFIED, so do not promise the money.
- **Wrong account number that does not exist.** The receiver's bank cannot credit it, so the money is returned. RBI counts a credit that fails because of wrong details as a failed transaction, so the time limits apply.
- **Payment cannot be stopped.** An RTGS payment is final and cannot be taken back after settlement.
- **Receiver's account is closed or frozen.** If the other bank cannot credit the account for any reason, it returns the money.
- **Transfers abroad.** The time limits here are for transfers inside India.

To avoid a wrong transfer, use the free name look-up before NEFT or RTGS. It shows the account holder's name as registered at the receiver's bank.

HDFC Bank's pages do not agree about compensation:

- The IMPS, NEFT and RTGS FAQ pages say that the bank pays no compensation if a transfer fails for technical reasons.
- HDFC Bank's Compensation Policy of September 2026, and RBI, say that the customer is compensated for a late return or credit.

This knowledge base follows RBI and the policy. The exact repo rate changes over time, so the voice agent does not quote a figure for the interest.

How long it takes to get money back from a wrong account is NOT VERIFIED.

Source: S1, S2, S3, S4, S5, S6, S8

## FAQs

### My HDFC Bank IMPS transfer was debited but not received. When will I get the money back?

Callers say:
- IMPS failed and my money is gone.
- The receiver did not get my instant transfer.
- IMPS kiya tha, paisa pahucha nahi.
- Account se kat gaya, saamne wale ko nahi mila.

Answer: For a transfer within India that can't be credited, the money must come back by the next calendar day. After that, the rule is 100 rupees for each day of delay. If that day has passed, I can connect you to a representative, so please keep the reference number ready.

Source: S1, S2

### How long does a failed NEFT from HDFC Bank take to return?

Callers say:
- My NEFT was not credited, will it come back?
- NEFT returned or not, how do I know?
- NEFT ka paisa wapas kab aata hai?
- NEFT fail ho gaya, kitna time lagega?

Answer: If the other bank can't credit it, it should send the money back within 2 business hours after the batch is completed. Your account is credited after HDFC Bank receives it. If the return is late, you should get interest for the delay.

Source: S2, S3, S5

### I sent money to the wrong account from HDFC Bank. Can I get it back?

Callers say:
- I typed one digit wrong in the account number.
- The money went to a stranger's account.
- Galat account mein paise chale gaye.
- Account number galat daal diya, paisa wapas milega?

Answer: Let me connect you to a representative now, so please keep the reference number ready. If that account doesn't exist, the money comes back on its own. If it belongs to someone else, the representative will check what is possible, but I can't promise a refund.

Source: S1, S3, S5, S6

### My RTGS from HDFC Bank has not reached. What should I do?

Callers say:
- I sent a big amount by RTGS and it is not there.
- RTGS is delayed, the seller is waiting.
- RTGS ka paisa abhi tak nahi pahucha.
- Badi rakam bheji thi, status kya hai?

Answer: The other bank has to credit an RTGS within 30 minutes of getting it. If it can't, it must return the money within 1 hour, or before the RTGS day ends if that is earlier. Please keep the UTR number ready, and I'll connect you to a representative.

Source: S4, S8

### Does HDFC Bank pay compensation for a late NEFT or RTGS?

Callers say:
- My NEFT was credited very late, do I get interest?
- What is the penalty for an RTGS delay?
- NEFT late hua to interest milta hai kya?
- RTGS mein deri hui, bank kuch dega?

Answer: Yes, if the bank credits or returns it late without a valid reason, its policy gives interest at RBI's repo rate plus 2 percent. It should be paid without you asking. The 100 rupees a day rule is for IMPS and UPI, not for NEFT or RTGS.

Source: S1, S2, S4

### What details do I need to trace an HDFC Bank transfer?

Callers say:
- What is a UTR number and why do you need it?
- How do I track my bank transfer?
- Transfer track karne ke liye kya chahiye?
- UTR number kahan milega?

Answer: Keep the reference number, the date, the amount and the receiver's bank ready. For NEFT and RTGS, the reference is called UTR, and for IMPS it is the RRN. With these, a representative can check the transfer, and I can connect you.

Source: S3, S6

## When to escalate to a human

A transfer that the HDFC Bank customer did not make, or made under pressure from a stranger, goes to a human before anything else. The number for unauthorised transactions is 1800 258 6161, and the cyber crime helpline is 1930.

These account-specific transfer cases also need a person:

- The return time has passed, and the money is not back.
- The money went to a wrong account. Transfer quickly.
- The transfer shows as successful, but the receiver's bank cannot find it.
- The compensation for a delay did not come.
- The amount is large, or the payment has a legal last date, such as a house purchase or tax.
- A business has many failed transfers in one file.

The voice agent can give the normal times. It cannot see the transfer, and it cannot promise that a wrong transfer will come back.

PhoneBanking is on 1800 1600 or 1800 2600, and on +91 22 6160 6160 from outside India.

The voice agent never asks for an OTP, PIN, CVV, password or full card number. An account number is given only to the representative, when it is needed for tracing.

Source: S9, S10, S11
