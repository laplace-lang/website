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
import lapis from './src/grammars/lapis.tmLanguage.json' with { type: 'json' };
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
						lang(lapis, ['lapis']),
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
						'language/posterior-quantities',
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
						{
							label: 'Official libraries',
							items: [
								'libraries/official',
								'libraries/official/gaussian-process',
								'libraries/official/axon',
								'libraries/official/axon-tutorial',
								'libraries/official/argus',
								'libraries/official/argus-tutorial',
							],
						},
					],
				},
				{
					label: 'Lapis',
					collapsed: true,
					items: [
						'lapis/why',
						'lapis/ideas',
						'lapis/words',
						{
							label: 'Use a sampler',
							collapsed: true,
							items: [
								'lapis/use/run',
								'lapis/use/built-in',
								'lapis/use/output',
							],
						},
						{
							label: 'Combine samplers',
							collapsed: true,
							items: [
								'lapis/combine/first',
								'lapis/combine/blocks',
								'lapis/combine/combining',
								'lapis/combine/adapt',
								'lapis/combine/init',
								'lapis/combine/population',
							],
						},
						{
							label: 'Laplace on Lapis',
							collapsed: true,
							items: [
								'lapis/laplace/target',
								'lapis/laplace/data',
								'lapis/laplace/function',
								'lapis/laplace/packages',
							],
						},
						{
							label: 'Stan on Lapis',
							collapsed: true,
							items: ['lapis/stan/run', 'lapis/stan/translate'],
						},
						{
							label: 'Write a kernel',
							collapsed: true,
							items: [
								'lapis/write/first',
								'lapis/write/position',
								'lapis/write/ending',
								'lapis/write/tuning',
								'lapis/write/adapt',
								'lapis/write/language',
								'lapis/write/leapfrog',
								{
									label: 'More examples',
									collapsed: true,
									items: [
										'lapis/write/examples',
										'lapis/write/examples/barker',
										'lapis/write/examples/slice',
										'lapis/write/examples/multiple-try',
										'lapis/write/examples/second-chance',
									],
								},
							],
						},
						{
							label: 'Advanced kernels',
							collapsed: true,
							items: [
								'lapis/advanced/memory',
								'lapis/advanced/curvature',
								'lapis/advanced/population',
								'lapis/advanced/batches',
								{
									label: 'More examples',
									collapsed: true,
									items: [
										'lapis/advanced/examples',
										'lapis/advanced/examples/persistent',
										'lapis/advanced/examples/constant-speed',
										'lapis/advanced/examples/second-path',
										'lapis/advanced/examples/careful-steps',
										'lapis/advanced/examples/few-directions',
										'lapis/advanced/examples/group-slice',
										'lapis/advanced/examples/group-mala',
										'lapis/advanced/examples/dream',
										'lapis/advanced/examples/diffusion',
										'lapis/advanced/examples/sgld',
										'lapis/advanced/examples/sghmc',
									],
								},
							],
						},
						{
							label: 'Test and share',
							collapsed: true,
							items: [
								'lapis/share/testing',
								'lapis/share/packages',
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
				{
					label: 'Laplace Tooling',
					collapsed: true,
					items: ['tooling', 'tooling/cmdlaplacer', 'tooling/python'],
				},
				{ label: 'Gallery', link: '/gallery/' },
				{
					label: 'Reference',
					collapsed: true,
					items: [
						'reference/cli',
						'reference/manifest',
						'reference/lockfile',
						'reference/grammar',
						'reference/lapis',
						'reference/errors',
					],
				},
			],
		}),
	],
});
