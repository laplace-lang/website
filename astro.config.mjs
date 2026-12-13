// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

// TextMate grammars copied from laplace_tools/vscode-laplace/syntaxes
// (run `npm run sync-grammars` to refresh). Code blocks on the site are
// highlighted exactly like the editor extension.
import laplace from './src/grammars/laplace.tmLanguage.json' with { type: 'json' };
import laplacelib from './src/grammars/laplacelib.tmLanguage.json' with { type: 'json' };
import laplacetest from './src/grammars/laplacetest.tmLanguage.json' with { type: 'json' };
import lapkernel from './src/grammars/lapkernel.tmLanguage.json' with { type: 'json' };
import lapsampler from './src/grammars/lapsampler.tmLanguage.json' with { type: 'json' };

/** @param {any} grammar @param {string[]} aliases */
const lang = (grammar, aliases = []) => ({ ...grammar, aliases });

export default defineConfig({
	site: 'https://laplace-lang.org',
	markdown: {
		remarkPlugins: [remarkMath],
		rehypePlugins: [rehypeKatex],
	},
	integrations: [
		starlight({
			title: 'Laplace',
			description:
				'A modern probabilistic programming language, built on top of Stan. Packages, reusable model components and custom samplers, compiled to plain, readable .stan.',
			logo: { src: './src/assets/logo.svg', alt: 'Laplace' },
			favicon: '/favicon.svg',
			components: {
				// Dark theme by default (see the component).
				ThemeProvider: './src/components/ThemeProvider.astro',
				// Docs and Gallery links in the header.
				SocialIcons: './src/components/SocialIcons.astro',
			},
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/laplace-lang/laplace' },
			],
			editLink: {
				baseUrl: 'https://github.com/laplace-lang/website/edit/main/',
			},
			customCss: [
				'@fontsource-variable/inter',
				'@fontsource-variable/jetbrains-mono',
				'katex/dist/katex.min.css',
				'./src/styles/theme.css',
			],
			expressiveCode: {
				themes: ['github-dark-default', 'github-light-default'],
				// No cut-off lines: error messages and signatures can be long.
				defaultProps: { wrap: true },
				shiki: {
					langs: [
						// `.stan` output is highlighted with the laplace grammar:
						// laplace is a superset of Stan's surface syntax.
						lang(laplace, ['stan']),
						lang(laplacelib),
						lang(laplacetest),
						lang(lapkernel),
						lang(lapsampler),
					],
				},
				styleOverrides: {
					borderRadius: '0.6rem',
					codeFontFamily: "'JetBrains Mono Variable', ui-monospace, monospace",
				},
			},
			sidebar: [
				{
					label: 'Get started',
					items: [
						'start/philosophy',
						'start/installation',
						'start/first-model',
						'start/for-stan-users',
					],
				},
				{
					label: 'The language',
					items: [
						'language/project-layout',
						'language/library-block',
						'language/namespaces',
						'language/visibility',
						'language/functions-as-arguments',
						'language/templates',
						'language/macros',
						'language/doc-comments',
						'language/generated-stan',
					],
				},
				{
					label: 'Libraries',
					items: [
						'libraries/using',
						'libraries/writing',
						'libraries/testing',
						'libraries/dependencies',
						'libraries/publishing',
						'libraries/official',
					],
				},
				{
					label: 'LapKernel',
					collapsed: true,
					items: [
						'lapkernel/why',
						'lapkernel/ideas',
						'lapkernel/words',
						{
							label: 'Use a sampler',
							collapsed: true,
							items: [
								'lapkernel/use/run',
								'lapkernel/use/built-in',
								'lapkernel/use/output',
							],
						},
						{
							label: 'Combine samplers',
							collapsed: true,
							items: [
								'lapkernel/combine/first',
								'lapkernel/combine/blocks',
								'lapkernel/combine/combining',
								'lapkernel/combine/adapt',
								'lapkernel/combine/init',
								'lapkernel/combine/population',
							],
						},
						{
							label: 'Write a kernel',
							collapsed: true,
							items: [
								'lapkernel/write/first',
								'lapkernel/write/position',
								'lapkernel/write/ending',
								'lapkernel/write/tuning',
								'lapkernel/write/adapt',
								'lapkernel/write/language',
								'lapkernel/write/leapfrog',
								{
									label: 'More examples',
									collapsed: true,
									items: [
										'lapkernel/write/examples',
										'lapkernel/write/examples/barker',
										'lapkernel/write/examples/slice',
										'lapkernel/write/examples/multiple-try',
										'lapkernel/write/examples/second-chance',
									],
								},
							],
						},
						{
							label: 'Advanced kernels',
							collapsed: true,
							items: [
								'lapkernel/advanced/memory',
								'lapkernel/advanced/curvature',
								'lapkernel/advanced/population',
								'lapkernel/advanced/batches',
								{
									label: 'More examples',
									collapsed: true,
									items: [
										'lapkernel/advanced/examples',
										'lapkernel/advanced/examples/persistent',
										'lapkernel/advanced/examples/constant-speed',
										'lapkernel/advanced/examples/second-path',
										'lapkernel/advanced/examples/careful-steps',
										'lapkernel/advanced/examples/few-directions',
										'lapkernel/advanced/examples/group-slice',
										'lapkernel/advanced/examples/group-mala',
										'lapkernel/advanced/examples/dream',
										'lapkernel/advanced/examples/diffusion',
										'lapkernel/advanced/examples/sgld',
										'lapkernel/advanced/examples/sghmc',
									],
								},
							],
						},
						{
							label: 'Test and share',
							collapsed: true,
							items: [
								'lapkernel/share/testing',
								'lapkernel/share/packages',
							],
						},
					],
				},
				{
					label: 'Backends',
					collapsed: true,
					items: [
						'backends/stan',
						'backends/jax',
						'backends/target',
						'backends/batches',
						'backends/choosing',
					],
				},
				{ label: 'Examples', link: '/examples/' },
				{ label: 'Gallery', link: '/gallery/' },
				{
					label: 'Reference',
					collapsed: true,
					items: [
						'reference/cli',
						'reference/manifest',
						'reference/lockfile',
						'reference/grammar',
						'reference/lapkernel',
						'reference/errors',
						'reference/design-decisions',
					],
				},
			],
		}),
	],
});
