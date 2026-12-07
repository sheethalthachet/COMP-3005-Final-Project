# Integration test (Step 8)

Sidharth Sajan (101338800)

Fresh database from `sql/DDL.sql` and `sql/DML.sql`, run on December 7, 2026. 64 of 64 checks passed.
Menus were driven with scripted input. Class registration was retested after Sheethal's fix (commit 9b072e8).

| Operation | Case | What was tested | Result |
|---|---|---|---|
| Login | success | Jon Snow logs in and reaches the role menu | Pass |
| Login | success | Cole Palmer logs in and reaches the role menu | Pass |
| Login | success | Sidharth Sajan logs in and reaches the role menu | Pass |
| Login | failure | wrong password rejected | Pass |
| 1 User registration | success | register a new member | Pass |
| 1 User registration | success | new member can log in | Pass |
| 1 User registration | failure | duplicate email | Pass |
| 1 User registration | failure | date of birth in the future | Pass |
| 2 Profile and goals | success | update phone | Pass |
| 2 Profile and goals | failure | badly formed email | Pass |
| 2 Profile and goals | success | new goal replaces the old one | Pass |
| 2 Profile and goals | failure | negative target | Pass |
| 3 Health history | success | log metrics without overwriting | Pass |
| 3 Health history | success | history shows entries | Pass |
| 3 Health history | failure | negative weight | Pass |
| 3 Health history | failure | no measurements entered | Pass |
| 4 PT scheduling | success | book a session | Pass |
| 4 PT scheduling | failure | trainer already booked | Pass |
| 4 PT scheduling | failure | trainer not available | Pass |
| 4 PT scheduling | failure | room already booked | Pass |
| 4 PT scheduling | success | reschedule | Pass |
| 4 PT scheduling | failure | cancel another member's session | Pass |
| 4 PT scheduling | success | cancel own session | Pass |
| 5 Set availability | success | add availability | Pass |
| 5 Set availability | failure | overlapping slot | Pass |
| 5 Set availability | failure | end before start | Pass |
| 5 Set availability | failure | bad date format | Pass |
| 6 Schedule view | success | PT sessions listed | Pass |
| 6 Schedule view | edge | cancelled session hidden | Pass |
| 6 Schedule view | success | classes listed | Pass |
| 7 Member lookup | success | find own client, any letter case | Pass |
| 7 Member lookup | failure | cannot see a non-client | Pass |
| 8 Class registration | success | register for a class | Pass |
| 8 Class registration | failure | register twice | Pass |
| 8 Class registration | failure | class full | Pass |
| 8 Class registration | failure | unknown class | Pass |
| 8 Class registration | failure | class overlaps one the member already has | Pass |
| 8 Class registration | failure | non-number typed as class ID | Pass |
| 8 Class registration | failure | very large class ID | Pass |
| 8 Class registration | failure | class overlaps the member's PT session | Pass |
| 8 Class registration | success | registration still works after the new checks | Pass |
| 9 Room booking | success | view a room schedule | Pass |
| 9 Room booking | success | assign a room to a PT session | Pass |
| 9 Room booking | failure | room too small | Pass |
| 9 Room booking | failure | double booking blocked by trigger | Pass |
| 10 Equipment maintenance | success | log an issue | Pass |
| 10 Equipment maintenance | success | assign the repair | Pass |
| 10 Equipment maintenance | success | resolve | Pass |
| 10 Equipment maintenance | failure | resolve an already resolved log | Pass |
| 10 Equipment maintenance | failure | unknown equipment | Pass |
| 11 Class management | success | create a class | Pass |
| 11 Class management | failure | trainer unavailable | Pass |
| 11 Class management | success | update a class | Pass |
| 11 Class management | failure | capacity above room size | Pass |
| 11 Class management | success | cancel a class and list members | Pass |
| 11 Class management | failure | cancel it again | Pass |
| 12 Billing and payment | success | generate an invoice | Pass |
| 12 Billing and payment | success | partial payment | Pass |
| 12 Billing and payment | failure | payment above balance | Pass |
| 12 Billing and payment | success | exact payment marks Paid | Pass |
| 12 Billing and payment | failure | invoice with no items | Pass |
| View, index, triggers | check | view returns both kinds | Pass |
| View, index, triggers | check | index exists | Pass |
| View, index, triggers | check | both triggers exist | Pass |

## Open

- Sheethal: please consider weekly recurring availability (operation 5). Only single time slots can be added now.
