# Diagrams

Show what the reader needs to trace or compare. Honor explicit format requirements. Reuse the author's artwork when it still matches the decisions. If it has an Excalidraw original, edit that file instead of redrawing it.

## Block and architecture diagrams

Default to **native Excalidraw drawings**: an editable `.excalidraw` file, plus a PNG exported from it and embedded in the document. Keep both. Treat a rough sketch as input, not the finished picture.

### The default look

| Element | Default | In the `.excalidraw` file |
| --- | --- | --- |
| Background | White | `appState.viewBackgroundColor: "#ffffff"` |
| Components | Hand-drawn rounded boxes, no fill | `rectangle`, `roundness: {"type": 3}`, `backgroundColor: "transparent"` |
| Lines | Hand-drawn | `roughness: 1` |
| Text | Handwritten Excalifont | `fontFamily: 5` |
| Unchanged | Dark ink | `strokeColor: "#1e1e1e"` |
| Changed | Orange, and the word "changed" | `strokeColor: "#f08c00"` |
| New | Blue, and the word "new" | `strokeColor: "#1971c2"` |
| Connections | Arrows with a number, a direction and a label | `arrow` bound to the boxes at both ends |

Export with Excalidraw itself so that the hand-drawn lines and font survive.

**When you plan, describe or hand over a figure instead of drawing it, write its look down too:** hand-drawn rounded boxes with no fill, handwritten labels, and what dark ink, orange and blue mean. Whoever draws it sees only what you wrote.

### What to show

- **Where things run.** Draw a labeled boundary for each cluster, service or process, and name who runs it. Draw a module inside the service it belongs to, not as a separate service.
- **What kind of traffic it is.** Keep everyday requests apart from one-time setup, provisioning and control operations, such as registering a device or issuing its key. Use separate figures or clearly labeled groups.
- **What moves.** Point each arrow the way the request goes and label it with the action or data. Where the caller's identity changes, such as a user's sign-in becoming a service's credential, say so on the arrow. Where order matters, number the steps or use a sequence diagram, in any format.

If the source leaves any of this out, flag the gap instead of guessing.

### If you cannot finish the picture

Inspect the exported image before placing it. If you cannot render, embed or inspect it, say which step is blocked and what remains. Don't silently replace the picture with Mermaid, a text sketch or the editable file alone. Only claim the steps you verified: an export isn't proof of insertion.

## Compare and check

1. Draw today, any interim stage and the target as separate figures, each complete from start to finish. Trace the same example through all of them. Shared parts keep the same position, name, shape and step number. Label what is new or changed in each. If a new step falls between two old ones, number it 2a rather than renumbering.
2. Check that a temporary copy, fallback or handoff hasn't survived in the target or its caption.
3. Caption each figure with the point it makes. Look for clipped labels, text across a line, arrows that overlap, and tiny type. Split a crowded drawing rather than shrinking it.

Keep the explanation in the document. For other diagram types, follow the destination's conventions. If embedding those diagrams isn't possible, offer a supported diagram or numbered text path and label the fallback.
