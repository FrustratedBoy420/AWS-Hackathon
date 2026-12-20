# Designing the family cookbook

The previous screen gave the recording setup, saved recipes and technical information similar visual weight. Repeated boxes, a generic illustration and identical headings made it hard to tell whose kitchen this was or where to start. This is a review of the interface. A cook and a learner still need to try it.

## What changed

- **Start with the kitchen.** The owner's palak chicken and mutton nihari sit inside arches inspired by Old Delhi and Lucknow. The arch, pierced jaali pattern, vine and Ottoman tulip are drawn in SVG. Ornament stays at the edges so the action labels and quantities have clear space.
- **Recognize the dish.** The same image appears in the recipe list and across the top of the opened recipe. Only the two dishes identified by the owner get matching automatic covers. Other recipes use a pattern until the cook picks a photo. The gallery adds no recipes, ingredients or steps.
- **Read at the stove.** Choose **Cook step by step** to see one instruction at a time. Previous and Next work with a keyboard. The cook's cue stays with its step. The full recipe keeps correction history and the original words available for comparison.
- **Switch scripts without losing your place.** English, Hindi and Urdu share the same controls. Urdu changes the reading direction. Fractions keep their digit order. Transcript quotes and technical evidence stay in their original form. The language selection lives in the browser.

## Write or repair a recipe

Choose **Write a recipe** to enter a dish name and up to 100 ordered instructions. An ingredient, measure and readiness cue are optional on each step. Leave an unknown measure blank. The app keeps phrases such as “one small brass bowl” literally.

Choose **Edit steps in a copy** after capture to start from the visible recipe and consult the original transcript. The editor is available for up to 100 steps. Review planned actions before turning them into written instructions. The copy starts with the incomplete flag set if the original was incomplete. The words in the editor stay in the language in which they were entered. The original remains unchanged. A written copy has its own history and no recorded clips. Add a new cover after saving. Deleting either recipe leaves the other in the book.

For imported speech, **Correct a copy** offers another option. Change the transcript and let the normal recipe pipeline interpret it again. Check the result before saving.

## Take a recipe with you

**Download PDF** appears after saving. Choose the reading language first. Open the file offline or print it on A4. Ingredients link to step numbers so separate additions stay distinct. Missing quantities remain unspecified. The cook’s cue appears just before the matching instruction. The document includes the cover if available, with the same photo priority as the recipe book.

The app renders the PDF locally with Typst and embedded fonts. The server accepts a saved recipe ID and one of the three interface languages. It uses a fixed template with recipe values passed as data. The PDF omits the full transcript, previous revisions, diagnostics and audio. A cue can still contain personal words. Check the file before sharing. The app cannot revoke downloaded copies.

## Check the experience

1. Navigate by Tab and Shift+Tab. Check visible focus, target sizes, labels and the skip link. Open a kitchen photo, use the arrow keys and press Escape. Check that focus returns to the opener.
2. Try English, Hindi and Urdu at phone and laptop widths. Check the longest labels and 2½ chamach. Zoom in, check wrapping and read the white heading against both photos. Confirm that recording state is available as text.
3. Save a typed recipe. Choose **Add photo** or **Change photo**. Try a gallery photo and a local file. Reopen after a restart. Remove the custom cover and check that the default returns. Delete the recipe and verify that its local copies disappear.
4. Download a saved sample in each language and check the marked replay, 2½ chamach, the milk cue and page order. Try replacing the photo and exporting again. Verify that incomplete recipes are labelled.
5. Ask a cook and a learner to find the corrected amount, play the earlier quote and find the cue before adding milk. Check assistive technology and wording with readers of each script. Automated checks alone cannot establish usability.

Useful references include W3C guidance on [reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html), [contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [focus](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html) and [direction in HTML](https://www.w3.org/International/questions/qa-html-dir).

## Assets and privacy

The project owner supplied all seven WebP photographs in `web/kitchen/` and approved their inclusion in the public pull request. These files ship with the app. Choosing or deleting a cover leaves the bundled gallery intact. Uploads made later stay in the local SQLite database as a display JPEG and a thumbnail. The server applies orientation and discards original metadata. The original file on the cook's device is untouched.

The fonts load from [web/fonts](../web/fonts/) with their SIL Open Font License files. Fontsource provided Cormorant Garamond 600 roman and italic (5.3.1), Source Sans 3, Noto Sans Devanagari and Noto Naskh Arabic (variable, 5.3.2). No external font service or photo service is needed.
