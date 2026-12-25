# Requirements: Keep Activities

## Problem

Anna leaves. She has open activities on customers: call this one, send that offer. You archive her user, and Odoo 17 deletes all of them. There is no message, and taking Anna out of the archive does not bring them back. We repeated this on Odoo 19, 18 and 17 before we built the module.

## The module must

1. Each activity on a record goes to the person who created it.
2. If that person is gone too, or cannot read the record, it goes to the user who archives. If the system archives, it goes to the administrator.
3. The activity says who had it before. Text and deadline stay the same.
4. Each new owner gets one message with a list, not one e-mail per activity.
5. The contact of the archived user gets a note: who received how many.

## Limits we chose

- Only for users that are archived after the installation. Activities that are already deleted do not come back.
- Personal to-dos without a record are still deleted.
- If neither the creator nor the user who archives can read a record, Odoo still deletes that activity. The note on the contact says how many.
- Quotations, tasks and customers of the user are not moved.
- Odoo 20 no longer deletes these activities, so you do not need this module there.
