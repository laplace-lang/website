import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';

export const collections = {
	docs: defineCollection({
		loader: docsLoader(),
		schema: docsSchema({
			extend: z.object({
				// Set on the pages in src/content/docs/gallery/. Every page that
				// has it is listed on /gallery/ (see GalleryList.astro).
				gallery: z
					.object({
						authors: z
							.array(z.object({ name: z.string(), url: z.url().optional() }))
							.min(1),
						repository: z.url(),
						// Laplace features the project relies on, shown as tags.
						features: z.array(z.string()).default([]),
						added: z.coerce.date(),
					})
					.optional(),
			}),
		}),
	}),
};
