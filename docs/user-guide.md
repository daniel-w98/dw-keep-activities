# User guide: Keep Activities

When someone leaves and you archive their user, their open activities move to a colleague instead of being deleted.

## Steps

1. Go to **Settings > Users & Companies > Users** and open the user.
2. Choose **Action > Archive**, as always.
3. Open the contact of this user to see who received the activities.

![The activity stays on the customer and shows who had it before](../dnw_mail_activity_keep/static/description/01_activity_ce.png)

*Community: The activity stays on the customer and shows who had it before.*

![The contact of the archived user shows who received the activities](../dnw_mail_activity_keep/static/description/02_contact_ce.png)

*Community: The contact of the archived user shows who received the activities.*

## Limits

- Only for users that are archived after the installation. Activities that are already deleted do not come back.
- Personal to-dos without a record are still deleted.
- If neither the creator nor the user who archives can read a record, Odoo still deletes that activity. The note on the contact says how many.
- Quotations, tasks and customers of the user are not moved.
- Odoo 20 no longer deletes these activities, so you do not need this module there.
