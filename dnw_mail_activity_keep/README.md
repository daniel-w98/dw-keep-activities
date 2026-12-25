# Keep Activities

When someone leaves and you archive their user, their open activities move to a colleague instead of being deleted.

## What it does

- Each activity on a record goes to the person who created it.
- If that person is gone too, or cannot read the record, it goes to the user who archives. If the system archives, it goes to the administrator.
- The activity says who had it before. Text and deadline stay the same.
- Each new owner gets one message with a list, not one e-mail per activity.
- The contact of the archived user gets a note: who received how many.

## How to use it

1. Go to **Settings > Users & Companies > Users** and open the user.
2. Choose **Action > Archive**, as always.
3. Open the contact of this user to see who received the activities.

## Limits

- Only for users that are archived after the installation. Activities that are already deleted do not come back.
- Personal to-dos without a record are still deleted.
- If neither the creator nor the user who archives can read a record, Odoo still deletes that activity. The note on the contact says how many.
- Quotations, tasks and customers of the user are not moved.
- Odoo 20 no longer deletes these activities, so you do not need this module there.

## Contact

Found a problem or missing something? Write to [hello@danielwidjojo.dev](mailto:hello@danielwidjojo.dev). Please add your Odoo version, the edition and the steps.

Need an Odoo implementation, a custom module or training? See [danielwidjojo.dev](https://danielwidjojo.dev).

## Licence

LGPL-3. Odoo is a trademark of Odoo S.A. This module is not made or endorsed by Odoo S.A.
