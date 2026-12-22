// @ts-check
import { defineConfig } from 'astro/config';

// https://astro.build/config
// When the company domain is ready: set site to it and add public/CNAME with the domain name.
export default defineConfig({
	site: 'https://afun-oy.github.io',
	security: {
		// The page may use its own style and icon, and nothing from anywhere else: no other sites, no forms.
		csp: {
			directives: ["default-src 'none'", "img-src 'self'", "base-uri 'none'", "form-action 'none'"],
		},
	},
});
