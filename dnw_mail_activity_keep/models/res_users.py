from collections import defaultdict

from markupsafe import Markup

from odoo import _, models
from odoo.exceptions import AccessError


class ResUsers(models.Model):
    _inherit = "res.users"

    def action_archive(self):
        """Hand over the open activities first: Odoo deletes the ones that are left."""
        self._dnw_hand_over_activities()
        return super().action_archive()

    def _dnw_hand_over_activities(self):
        """Give each activity on a record to its creator, else to the user who archives, else to the administrator."""
        activities = self.env["mail.activity"].sudo().search([("user_id", "in", self.ids), ("res_model", "!=", False), ("res_id", "!=", 0)])
        others = self.env.user | self.env.ref("base.user_admin", raise_if_not_found=False) if activities else self.browse()
        moved = defaultdict(self.env["mail.activity"].sudo().browse)
        lost = defaultdict(int)
        for model, group in activities.grouped("res_model").items():
            if model not in self.env:
                continue
            records = self.env[model].sudo().browse(set(group.mapped("res_id"))).exists()
            todo = group.filtered(lambda activity: activity.res_id in records._ids)
            candidates = [*todo.grouped("create_uid").items(), *((other, todo) for other in others)]
            if not hasattr(self.env[model], "message_subscribe"):
                candidates = []  # Odoo cannot give activities of such a model to somebody else
            for user, wanted in candidates:
                wanted &= todo
                if not wanted or user in self or not user.active or not user._is_internal():
                    continue
                readable = user._dnw_readable(records.browse(set(wanted.mapped("res_id"))))
                taken = wanted.filtered(lambda activity: activity.res_id in readable._ids)
                todo -= taken
                for old_user, part in taken.grouped("user_id").items():
                    moved[old_user, user] |= part
            for activity in todo:
                lost[activity.user_id] += 1
        for (old_user, new_user), part in moved.items():
            before = Markup("<p>%s</p>") % _("Taken over from %s.", old_user.name)
            for activity in part:
                # quick update: no separate e-mail for every activity
                activity.with_context(mail_activity_quick_update=True).write({"user_id": new_user.id, "note": before + (activity.note or "")})
        self._dnw_tell_about_activities(moved, lost)

    def _dnw_readable(self, records):
        """The records this user can read, with all their own companies switched on."""
        records = records.with_user(self).with_context(allowed_company_ids=self.company_ids.ids)
        try:
            records.check_access_rights("read")
        except AccessError:
            return records.browse()
        return records._filter_access_rules("read")

    def _dnw_tell_about_activities(self, moved, lost):
        """One message to each new owner, and one note on the contact of the archived user."""
        for (old_user, new_user), part in moved.items():
            names = [activity.res_name or activity.display_name for activity in part[:20]]
            body = Markup("<p>%s</p><ul>%s</ul>") % (
                _("%(name)s was archived. These open activities are now yours (%(count)s):", name=old_user.name, count=len(part)),
                Markup("").join(Markup("<li>%s</li>") % name for name in names),
            )
            if len(part) > len(names):
                body += Markup("<p>%s</p>") % _("And %s more.", len(part) - len(names))
            old_user.partner_id.sudo().with_context(mail_notify_author=True).message_notify(
                partner_ids=new_user.partner_id.ids,
                subject=_("Activities of %s", old_user.name),
                body=body,
            )
        for old_user in self:
            lines = [(new.name, len(part)) for (old, new), part in moved.items() if old == old_user]
            if lost[old_user]:
                lines.append((_("Deleted, because neither the creator nor you can read the record"), lost[old_user]))
            if lines:
                old_user.partner_id.sudo()._message_log(body=Markup("<p>%s</p><ul>%s</ul>") % (
                    _("User archived. Open activities were handed over:"),
                    Markup("").join(Markup("<li>%s: %s</li>") % line for line in lines),
                ))
