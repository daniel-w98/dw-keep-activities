# Keep Activities for Odoo 18

When someone leaves and you archive their user, their open activities move to a colleague instead of being deleted. Free and open source.

![The activity stays on the customer and shows who had it before](dnw_mail_activity_keep/static/description/01_activity_ee.png)

## The problem

Anna leaves. She has open activities on customers: call this one, send that offer. You archive her user, and Odoo 18 deletes all of them. There is no message, and taking Anna out of the archive does not bring them back.

## What it does

- Each activity on a record goes to the person who created it.
- If that person is gone too, or cannot read the record, it goes to the user who archives. If the system archives, it goes to the administrator.
- The activity says who had it before. Text and deadline stay the same.
- Each new owner gets one message with a list, not one e-mail per activity.
- The contact of the archived user gets a note: who received how many.

## Install

1. Download this repository, branch `18.0`, and add its folder to `addons_path`.
2. Restart Odoo. Turn on developer mode and choose **Apps > Update Apps List**.
3. Remove the **Apps** filter, search for **Keep Activities** and press **Activate**.

It needs: Discuss (always there). Try new modules on a copy of your database first.

## Good to know

- This branch is for Odoo 18. Branches `19.0` and `17.0` are for Odoo 19 and 17.
- Only for users that are archived after the installation. Activities that are already deleted do not come back.
- Personal to-dos without a record are still deleted.
- If neither the creator nor the user who archives can read a record, Odoo still deletes that activity. The note on the contact says how many.
- Quotations, tasks and customers of the user are not moved.
- Odoo 20 no longer deletes these activities, so you do not need this module there.

## Documents

- [User guide](docs/user-guide.md)
- [Requirements](docs/requirements.md)
- [Test report](docs/test-report.md)

## Help and contact

Found a problem or missing something? Write to [hello@danielwidjojo.dev](mailto:hello@danielwidjojo.dev). Please add your Odoo version, the edition and the steps.

Need an Odoo implementation, a custom module or training? See [danielwidjojo.dev](https://danielwidjojo.dev).

## Licence

[LGPL-3](LICENSE). Odoo is a trademark of Odoo S.A. This module is not made or endorsed by Odoo S.A.
