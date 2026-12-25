from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestKeepActivities(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.anna, cls.ben, cls.boss = (
            new_test_user(cls.env, login=f"dnw_{name}", name=name.title(), groups=groups)
            for name, groups in (("anna", "base.group_user"), ("ben", "base.group_user"), ("boss", "base.group_user,base.group_erp_manager"))
        )
        cls.customer = cls.env["res.partner"].create({"name": "Customer A"})

    def _activity(self, creator=None, user=None, record=None, **vals):
        record = record or self.customer
        return self.env["mail.activity"].with_user(creator or self.ben).sudo().create({
            "res_model_id": self.env["ir.model"]._get_id(record._name),
            "res_id": record.id,
            "user_id": (user or self.anna).id,
            "activity_type_id": self.env.ref("mail.mail_activity_data_todo").id,
            "summary": "Call back",
            "note": "<p>Ask for the size</p>",
            "date_deadline": fields.Date.today() + timedelta(days=3),
            **vals,
        })

    def _archive(self, users=None, by=None):
        (users or self.anna).with_user(by or self.boss).action_archive()
        self.env.flush_all()
        self.env.invalidate_all()

    def test_goes_to_the_creator(self):
        activity = self._activity()
        deadline = activity.date_deadline
        self._archive()
        self.assertFalse(self.anna.active)
        self.assertTrue(activity.exists())
        self.assertEqual(activity.user_id, self.ben)
        self.assertEqual((activity.summary, activity.date_deadline), ("Call back", deadline))
        self.assertIn("Taken over from Anna.", activity.note)
        self.assertIn("Ask for the size", activity.note)

    def test_own_activity_goes_to_who_archives(self):
        activity = self._activity(creator=self.anna)
        self._archive()
        self.assertEqual(activity.user_id, self.boss)

    def test_archived_creator_is_skipped(self):
        activity = self._activity()
        self.ben.with_user(self.boss).action_archive()
        self._archive()
        self.assertEqual(activity.user_id, self.boss)

    def test_two_users_at_once(self):
        first, second = self._activity(creator=self.ben), self._activity(creator=self.anna, user=self.ben)
        self._archive(self.anna | self.ben)
        self.assertEqual((first | second).user_id, self.boss)

    def test_portal_creator_is_skipped(self):
        portal = new_test_user(self.env, login="dnw_portal", groups="base.group_portal")
        activity = self._activity(creator=portal)
        self._archive()
        self.assertEqual(activity.user_id, self.boss)

    def test_new_owner_must_read_the_record(self):
        """Ben cannot read the record, so the activity goes to the administrator who archives."""
        self.env["ir.rule"].create({
            "name": "not for Ben",
            "model_id": self.env["ir.model"]._get_id("res.partner"),
            "domain_force": f"[('id', '!=', {self.customer.id})] if user.id == {self.ben.id} else [(1, '=', 1)]",
        })
        activity = self._activity()
        self._archive()
        self.assertEqual(activity.user_id, self.boss)

    def test_archive_by_the_system(self):
        activity = self._activity(creator=self.anna)
        self.anna.with_user(self.env.ref("base.user_root")).action_archive()
        self.assertEqual(activity.user_id, self.env.ref("base.user_admin"))

    def test_deleted_record_does_not_stop_the_archive(self):
        partner = self.env["res.partner"].create({"name": "Gone"})
        activity = self._activity(record=partner)
        self.env.flush_all()
        self.env.cr.execute("DELETE FROM res_partner WHERE id = %s", [partner.id])
        self.env.invalidate_all()
        self._archive()
        self.assertFalse(self.anna.active)
        self.assertFalse(activity.exists())

    def test_messages(self):
        self._activity()
        self._activity()
        self._activity(creator=self.anna)
        before = self.env["mail.message"].search([], order="id desc", limit=1).id
        self._archive()
        messages = self.env["mail.message"].search([("id", ">", before)])
        to_ben = messages.filtered(lambda m: m.message_type == "user_notification" and self.ben.partner_id in m.partner_ids)
        to_boss = messages.filtered(lambda m: m.message_type == "user_notification" and self.boss.partner_id in m.partner_ids)
        self.assertEqual((len(to_ben), len(to_boss)), (1, 1), "one message each, not one per activity")
        self.assertIn("now yours (2)", to_ben.body)
        self.assertEqual(to_boss.notified_partner_ids, self.boss.partner_id, "who archives is told as well")
        log = messages.filtered(lambda m: m.model == "res.partner" and m.res_id == self.anna.partner_id.id and m.message_type == "notification")
        self.assertIn("Ben: 2", log.body)
        self.assertIn("Boss: 1", log.body)

    def test_nobody_can_read_the_record(self):
        """The activity cannot be kept, but the contact says so."""
        ids = (self.ben | self.boss | self.env.ref("base.user_admin")).ids
        self.env["ir.rule"].create({
            "name": "for nobody here",
            "model_id": self.env["ir.model"]._get_id("res.partner"),
            "domain_force": f"[('id', '!=', {self.customer.id})] if user.id in {ids} else [(1, '=', 1)]",
        })
        activity = self._activity()
        self._archive()
        self.assertFalse(activity.exists())
        self.assertIn("neither the creator nor you can read the record: 1", self.anna.partner_id.message_ids[:1].body)

    def test_nothing_to_hand_over(self):
        before = self.env["mail.message"].search([], order="id desc", limit=1).id
        self._archive()
        self.assertFalse(self.env["mail.message"].search([("id", ">", before), ("message_type", "=", "user_notification")]))

    def test_other_users_keep_their_activities(self):
        activity = self._activity(user=self.ben)
        self._archive()
        self.assertEqual(activity.user_id, self.ben)
        self.assertNotIn("Taken over", activity.note)

    def test_unarchive_changes_nothing(self):
        activity = self._activity()
        self._archive()
        self.anna.with_user(self.boss).action_unarchive()
        self.assertEqual(activity.user_id, self.ben)

    def test_personal_todo_is_still_deleted(self):
        todo = self.env["mail.activity"].create({"user_id": self.anna.id, "summary": "Buy milk", "activity_type_id": self.env.ref("mail.mail_activity_data_todo").id})
        self._archive()
        self.assertFalse(todo.exists())
