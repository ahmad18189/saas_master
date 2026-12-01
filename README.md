### SaaS Master

SaaS control plane: landing, signup wizard, tenant provisioning

### Configuration

Set these keys in the master site's `site_config.json` or in `common_site_config.json`. When a key is missing, the original flexloopers.com production value is used, so existing servers keep working without changes.

| Key | Default | Used for |
|-----|---------|----------|
| `saas_base_domain` | `flexloopers.com` | Store addresses (`<subdomain>.<domain>`), signup and login pages, SSL, demo store links |
| `saas_master_url` | `https://<saas_base_domain>` | Public URL of the master site |
| `saas_public_ip` | `167.99.228.61` | Fallback `?site=` links while a store's DNS or HTTPS is pending |
| `saas_tenant_port` | `8081` | Port for those fallback links |
| `saas_contact_email` | `dev@<saas_base_domain>` | Default contact address on the marketing pages |

Example:

```bash
bench --site <master-site> set-config saas_base_domain example.com
```

Changing `saas_base_domain` only affects stores created afterwards. Existing Tenant Site records keep their site names. Text already saved in the landing editor or in Signup Aside Step records keeps the old domain until you edit it.

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app saas_master
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/saas_master
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
