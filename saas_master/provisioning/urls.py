"""Public addresses for the master site and tenant stores (DNS multitenant + HTTPS).

Every value can be set in site_config.json or common_site_config.json, so the
platform can move to another domain or server without code changes:

  saas_base_domain    stores live at <subdomain>.<saas_base_domain>
  saas_master_url     public URL of the master site (default: https://<saas_base_domain>)
  saas_public_ip      server IP used by the legacy ?site= fallback links
  saas_tenant_port    port used by the legacy ?site= fallback links
  saas_contact_email  default contact address on the marketing pages
                      (default: dev@<saas_base_domain>)

When a key is missing, the original flexloopers.com production values are used.

Text shown to people can contain the placeholder {base_domain}; expand_domain()
swaps it for the configured domain.
"""

import frappe

DEFAULT_BASE_DOMAIN = "flexloopers.com"
DEFAULT_PUBLIC_IP = "167.99.228.61"
DEFAULT_TENANT_PORT = 8081
DOMAIN_PLACEHOLDER = "{base_domain}"


def _conf(key: str):
	"""Read a config key; returns None outside a site context."""
	try:
		return frappe.conf.get(key)
	except Exception:
		return None


def _text(key: str) -> str:
	return str(_conf(key) or "").strip()


def get_base_domain() -> str:
	return _text("saas_base_domain").lower().strip(".") or DEFAULT_BASE_DOMAIN


def get_master_url() -> str:
	return _text("saas_master_url").rstrip("/") or f"https://{get_base_domain()}"


def get_public_ip() -> str:
	return _text("saas_public_ip") or DEFAULT_PUBLIC_IP


def get_tenant_port() -> int:
	try:
		return int(_conf("saas_tenant_port") or DEFAULT_TENANT_PORT)
	except (TypeError, ValueError):
		return DEFAULT_TENANT_PORT


def get_contact_email() -> str:
	return _text("saas_contact_email") or f"dev@{get_base_domain()}"


def expand_domain(text):
	"""Replace {base_domain} in user-facing text with the configured domain."""
	if isinstance(text, str) and DOMAIN_PLACEHOLDER in text:
		return text.replace(DOMAIN_PLACEHOLDER, get_base_domain())
	return text


def site_name_for(subdomain: str) -> str:
	"""Full site name (also the store's hostname) for a subdomain."""
	return f"{subdomain}.{get_base_domain()}"


def strip_base_domain(host: str) -> str:
	"""'fashion.example.com' -> 'fashion' when example.com is the base domain."""
	suffix = "." + get_base_domain()
	return host[: -len(suffix)] if host.endswith(suffix) else host


def master_url(path: str = "/") -> str:
	return get_master_url() + path


def tenant_url(site_name: str) -> str:
	"""Canonical HTTPS URL for a tenant store under DNS multitenant."""
	return f"https://{site_name}"


def tenant_ip_url(site_name: str, path: str = "/") -> str:
	"""Legacy clickable IP link that opens a specific tenant store via ?site=."""
	return f"http://{get_public_ip()}:{get_tenant_port()}{path}?site={site_name}"
