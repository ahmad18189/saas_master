import re

import frappe
from frappe import _
from frappe.model.document import Document

from saas_master.provisioning.urls import site_name_for

SUBDOMAIN_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,30}$")

RESERVED_SUBDOMAINS = {
	"www", "api", "mail", "smtp", "ftp", "admin", "administrator", "master",
	"saas", "app", "desk", "erp", "erpnext", "frappe", "shop", "store", "blog",
	"docs", "help", "support", "status", "test", "demo", "staging", "dev",
	"cdn", "assets", "static", "portal", "billing", "pay", "payment", "secure",
	"vpn", "ns1", "ns2", "ecomearce",
}


def subdomain_issue(subdomain: str, exclude_tenant: str | None = None) -> str:
	"""Return issue code: invalid | reserved | taken | '' if OK."""
	subdomain = (subdomain or "").strip().lower()
	if not SUBDOMAIN_RE.match(subdomain):
		return "invalid"
	if subdomain in RESERVED_SUBDOMAINS:
		return "reserved"

	site_name = site_name_for(subdomain)
	filters = {"subdomain": subdomain, "status": ["!=", "Dropped"]}
	if exclude_tenant:
		filters["name"] = ["!=", exclude_tenant]
	if frappe.db.exists("Tenant Site", filters):
		return "taken"

	# Also check the bench sites directory (covers manually created sites)
	import os

	from frappe.utils import get_bench_path

	if os.path.isdir(os.path.join(get_bench_path(), "sites", site_name)):
		return "taken"
	return ""


_SUBDOMAIN_MESSAGES = {
	"invalid": "Subdomain must be 3-31 characters: lowercase letters, digits and dashes, starting with a letter or digit.",
	"reserved": "This subdomain is reserved.",
	"taken": "This subdomain is already taken.",
}


def validate_subdomain(subdomain: str, exclude_tenant: str | None = None) -> str:
	"""Validate a subdomain and return the reason it is unavailable, or '' if OK."""
	code = subdomain_issue(subdomain, exclude_tenant=exclude_tenant)
	msg = _SUBDOMAIN_MESSAGES.get(code)
	return _(msg) if msg else ""


class TenantSite(Document):
	def before_insert(self):
		# runs before autoname (name = site_name)
		self.subdomain = (self.subdomain or "").strip().lower()
		self.site_name = site_name_for(self.subdomain)

	def validate(self):
		self.subdomain = (self.subdomain or "").strip().lower()
		if self.is_new():
			reason = validate_subdomain(self.subdomain)
			if reason:
				frappe.throw(reason)
		# Existing stores keep their site name even if saas_base_domain changes later.
		if self.is_new() or not self.site_name:
			self.site_name = site_name_for(self.subdomain)
		if not self.site_url:
			self.site_url = f"https://{self.site_name}"
		if not self.status_token:
			self.status_token = frappe.generate_hash(length=32)
