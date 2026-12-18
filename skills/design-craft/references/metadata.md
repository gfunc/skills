# Metadata

This reference owns metadata checks that match a page's audience and journey. Use the project's existing metadata pattern.

## Check every routed page

Inspect the metadata that the served page emits. Check for competing definitions and duplicate tags.

Verify that the title identifies the page's task or location. Verify that the document language matches its content. Check that indexing directives match the route's actual access intent.

For a private route, verify the title, language, and indexing intent. Do not require public search metadata or a sharing preview for a route that has no public audience.

For a public searchable route, check the description, canonical URL, and indexing directives against the product's intent. Keep corrections within the existing metadata owner.

## Check sharing only when the journey uses it

When sharing is part of the journey, verify the preview on a real shareable URL. A localhost URL, a private route, or source markup alone cannot establish what a recipient will see.

Check the preview title, description, image, and canonical URL against the shared page. Use absolute image URLs where the metadata format requires them. Confirm that the rendered preview matches the intended audience and content.

When sharing is outside the journey, record the preview check as not applicable. Do not add sharing metadata as an optional improvement without a product reason.

Keep metadata corrections separate from unrelated page changes. A metadata check does not justify a framework or library migration.

## Credits

This guidance adapts `fixing-metadata` from `ibelick/skills` at the pinned revision. The guidance is paraphrased, and no upstream text is reproduced. The upstream study is vendored at [`fixing-metadata.upstream.md`](vendor/ibelick/fixing-metadata.upstream.md), with its revision and hash in [`PROVENANCE.md`](vendor/PROVENANCE.md).
