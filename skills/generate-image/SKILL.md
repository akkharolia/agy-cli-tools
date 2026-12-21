---
name: generate-image
description: Generate or edit images with Google Antigravity through the generate_image tool. Use when the user asks to create, draw, design or edit an image, banner, illustration, icon, mockup or product shot, or drops in a logo, photo or reference image to use in a new image.
---

# Generate an image

Use the `generate_image` tool of the `antigravity-image` MCP server. It runs on the user's own Antigravity account and image quota.

## Steps

1. **Write the prompt.** Describe the subject, style, composition, lighting and colors. Put any text that must appear in the image in quotes. Ask the user only if you cannot tell what the image should show.
2. **Pick `aspect_ratio`** from where the image will be used: 16:9 for banners, 9:16 for stories, 1:1 for icons and avatars.
3. **Add reference images** in `image_paths`, as absolute paths, 3 at most.
   - For an image the user dropped or pasted, use the path in its `[Image: source: ...]` line. If there is no path, ask for one.
   - In the prompt, say what each image is for, such as "use the first image as the logo, unchanged".
   - Convert an SVG to PNG first.
4. **Call `generate_image`.** Make one image unless the user asked for more, because each one uses quota.
5. **Look at the result** with the Read tool. Check it against the request, especially text, logos and hands. Tell the user about any flaw instead of regenerating without asking.
6. **Copy it** to where the user wants it, or into the project's image folder. The returned path is inside Antigravity's own data folder. Do not overwrite an existing file. Give the user the final path.

## Exact logos

Image models redraw logos and small text slightly wrong. When a logo must be exact, generate the image without it, leave clear space, and place the real logo file on top with an image tool or in the page's code.

## Errors

- **Signed out:** the tool opens Google sign-in in the browser and waits up to 5 minutes. Tell the user before the call if you know they are signed out. If sign-in fails, ask them to run the command in the error message.
- **Quota exhausted:** tell the user when it resets, if the error says so. Do not retry.
- **`agy` not installed:** send the user to https://antigravity.google/docs/cli/install. Do not install it without asking.
