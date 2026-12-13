# VeriBench conversion and screening (IREL, Lean 4.24.0 + Mathlib, trusted judge)

- candidates (Pre, Post_prop, correctness_thm present; no `sorry` outside comments): 310
- converted: 275; skipped: 35
- reference compiles: 255
- reference passes all visible tests (eligible): 254
- gold proofs still prove the converted theorem (faithfulness): 252 of 254 eligible
- condition T (frozen portfolio proves the reference): 129 of 254 eligible (50.8%)

Skip reasons: [["unsupported parameter or return type", 14], ["no single-line equality unit test", 4], ["theorem inside the implementation section", 4], ["main function has no explicit parameters", 3], ["unexpected section order", 2], ["cannot parse def myFactorial (pattern-matching definition?)", 1], ["cannot parse def myPower (pattern-matching definition?)", 1], ["cannot parse def myMinList (pattern-matching definition?)", 1], ["cannot parse def myProductList (pattern-matching definition?)", 1], ["cannot parse def myMaxList (pattern-matching definition?)", 1], ["cannot parse def myReverse (pattern-matching definition?)", 1], ["cannot parse def safeFindLast (pattern-matching definition?)", 1], ["no return type on testService", 1]]

| set | eligible | T closed | gold proof ok |
|---|---|---|---|
| aerospace_set | 20 | 8 | 19 |
| compilers_set | 20 | 12 | 20 |
| concurrent_set | 20 | 9 | 20 |
| critical_infra_set | 20 | 12 | 20 |
| easy_set | 16 | 6 | 16 |
| finance_set | 20 | 7 | 20 |
| gov_cert_set | 20 | 15 | 19 |
| hardware_set | 3 | 0 | 3 |
| humaneval_set | 8 | 2 | 8 |
| hypervisor_set | 9 | 2 | 9 |
| medical_oss_set | 20 | 7 | 20 |
| memory_bugs_set | 15 | 9 | 15 |
| os_embedded_set | 20 | 13 | 20 |
| regulated_set | 20 | 9 | 20 |
| rfc_set | 19 | 16 | 19 |
| security_set | 4 | 2 | 4 |
