# Markdown

- For a new file, follow the repository's directory, naming, front matter and heading conventions. Preserve them when revising. Keep the diff focused; don't reflow unrelated paragraphs.
- Use relative links to repository files and the target renderer's heading anchors. Link directly to the example or section, not just the appendix.
- For block and architecture diagrams, save the rendered image in the repository's usual asset directory and embed it with a relative image path and useful alt text. Check that the file exists and the preview shows the image. Keep the editable `.excalidraw` file beside it unless the project keeps sources elsewhere. For other diagrams, use fences only if the renderer supports them.
- Reopen the saved file and review the diff against the latest source. Check spacing, heading levels, fences, tables, relative paths and anchors. Run applicable documentation checks and preview the rendered page when available. Return the path and distinguish source checks from rendered checks.
