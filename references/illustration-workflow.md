# Illustration Workflow

Illustrations support the finished long-form article. A failure in image acquisition can make the run `部分完成`; it must not erase completed text deliverables.

Use the caption prefix for the target language from [edition settings](editions.md). Keep manifest keys stable.

## Select and source

Use the confirmed image count. When the user leaves the count open, choose 5 to 10 positions in the final article where an image materially helps the reader understand a person, object, event, document, place, or comparison. Do not add an irrelevant image to meet the count.

Select images by subject relevance, technical quality, provenance, and the absence of visible watermarks. Rights status is recorded for later human review; it is not a gate for image selection or completion. Do not reject, replace, or omit an otherwise suitable image merely because its rights are unknown, unstated, or not explicitly reusable. When no explicit license or permission is found, include the image and mark it `授权状态：需人工确认` unless the source clearly states a restriction that makes use unsuitable. Never describe copyright as cleared without supporting terms; the publication decision remains with the user.

For each position, inspect the source page for the highest available original image rather than accepting a thumbnail or search preview. Reject visible watermarks. Also reject placeholders, CAPTCHA pages, error images, misleading crops, duplicate photographs, and images whose subject or attribution is unclear.

Download accepted candidates into the run's temporary workspace. Use contiguous two-digit names with the real extension:

```text
插图-01-简短内容标签.jpg
插图-02-简短内容标签.png
```

## Verification

Inspect the original pixels before reading the proposed caption. Record visible objects, people, actions, and legible text in the temporary workspace. Use OCR for dense text if available and verify its reading against the pixels. Inspect the edges for watermarks, edits, or a misleading crop.

Compare this description with the archive ID, author, place, capture date, and source page. Distinguish capture from publication dates. Confirm names and events from the source. Separate historical context or illustrative material from coverage of the current event. Check each claim in the caption against the image and the source. Replace a candidate when you cannot resolve a conflict.

Keep identity evidence and reuse terms separate. For a reuse claim, record the exact terms page and applicable conditions in `授权与署名`. Flag uncertain rights for the user.

Before accepting an image, verify all of the following:

- The file is non-empty.
- Its signature and decoded pixels identify an actual image.
- The full image opens in a decoder.
- The visual subject matches the intended article position.
- The extension matches the detected format.
- Width and height were measured from the downloaded pixels.
- The long edge is at least 1200 pixels when a suitable source exists.
- The same photograph is not saved twice.

Run the delivery validator with Pillow. It checks container integrity, decodes frames, and warns about similar first frames. It limits a file to 1,000 frames, 90 million pixels per frame, and 200 million pixels in total. The decoder can impose tighter limits. For files over budget, find a suitable original within the limits. If decoding is unavailable, preserve the text as a partial delivery. Compare similar images side by side. Check crops and edited copies even when the validator reports no similarity.

Never upscale an image to fabricate the 1200-pixel threshold. If only a smaller genuine original exists, use the best available version and record:

```text
分辨率说明：低于1200像素；为可获得的最佳原始版本
```

Allow up to three candidates per intended position. If a download is corrupt or not an image, remove it in the temporary workspace and try a verified backup URL. If fewer than the confirmed minimum remain, finalize the text deliverables as `部分完成` and report the actual image count.

## Private visual record

After selecting the final files, run `python "<skill-root>/scripts/image_checks.py" "<edition-workspace>/staging"`. Save its JSON outside staging as visual.json. For each image put your independent description in `observation` and the evidence linking the subject to the source and article position in `match`. Include any OCR uncertainty. The command records the exact image and manifest fingerprints. Repeat the affected inspection after changing a file, caption, position or rights entry. A similarity warning calls for side-by-side review. A fingerprint cannot identify a person or prove reuse rights.

## Placement

Number files in reading order. Match each manifest header, filename, and embed to that order. Use a bare filename as the Markdown target. Avoid spaces, parentheses, and URL delimiters in new filenames. Recheck the actual image and neighboring paragraphs after any move. A matching sequence alone cannot establish subject identity.

Only after the prose, insertion positions, downloads, and checks are complete should accepted images be placed in the delivery folder. Insert each image between complete paragraphs with blank lines around it:

```markdown
![建议图注](插图-01-简短内容标签.jpg)

*图注：建议图注*
```

Do not split a sentence, heading, quotation, list, or table with an image. Every local image must be embedded exactly once in `终稿.md`. The compact article must contain no images or captions.

Write captions as the same narrator who wrote the article. Use one or two concrete sentences to connect the visible subject to the surrounding point. Avoid news-release boilerplate, repeated source attributions, unsupported emotional interpretation, and captions that merely restate the image. Attribution and rights information belong in `插图网址.txt`, not as a formal paragraph pasted into the caption.

## Manifest

`插图网址.txt` must have exactly one entry for every delivered image and no entry without a local file:

```text
[插图 01]
本地文件名：插图-01-简短内容标签.jpg
插入位置：在“终稿中位置前的短句”之后、“终稿中位置后的短句”之前（小节标题）
建议图注：说明图片内容与正文关系的简短图注
图片尺寸：1200×800
直接图片 URL：https://example.com/image.jpg
来源页面：https://example.com/source
作者或机构：作者姓名或机构名称
授权与署名：具体授权名称及要求的署名文字
授权状态：已确认可复用 / 需人工确认
确认状态：已下载并验证
```

Use measured dimensions, the direct URL that produced the local file, and a source page that supports identity, authorship, and reuse terms when available. Do not infer a license from a host, a news article, a search result, or the absence of a copyright notice.

`确认状态：已下载并验证` describes technical verification only. A `完成` delivery can still contain images marked `授权状态：需人工确认`; report those unresolved rights explicitly.
