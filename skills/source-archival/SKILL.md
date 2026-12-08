---
name: source-archival
description: Archive immutable PDF, HTML, and PNG screenshot copies of web/academic sources (with optional Proton Drive upload) using source-archiver, and upload/manage single or batch media assets on Cloudinary using cloudinary-uploader.
---

# Source Archival & Media Uploads

Use this skill when preserving immutable archival copies of academic papers or web references (`source-archiver`) or uploading/managing article figures and images on Cloudinary (`cloudinary-uploader`).

## 1. Archive an Academic or Web Source (`source-archiver`)

### Multi-tier capture (PDF → HTML → optional Proton Drive upload)

```bash
source-archiver capture "$URL" \
  --output-dir "${SOURCE_ARCHIVE_DIR:-./archives}" \
  ${DOI:+--doi "$DOI"} \
  ${TITLE:+--title "$TITLE"}
```

Useful flags:
- `--pdf-url <url>` (repeatable) — supply known PDF URLs directly (e.g. `citation_pdf_url` from `scholar-scraper`)
- `--unpaywall-email <email>` — enable Unpaywall OA PDF discovery
- `--tiers <list>` — override tier order
- `--upload-proton` — upload the resulting immutable archive to Proton Drive (configure `--proton-root` / `--proton-subdir` or env file via `--env-file`)
- `--no-public-url` — skip generating a public viewer link on Proton Drive

### Dry-run PDF candidate discovery (no download)

```bash
source-archiver discover-pdf "$URL" ${DOI:+--doi "$DOI"}
```

### Clean PNG webpage screenshot (Playwright Chromium)

```bash
source-archiver screenshot "$URL" \
  --output-dir "${SOURCE_ARCHIVE_DIR:-./archives}" \
  --full-page \
  ${TITLE:+--title "$TITLE"}
```

(Cookie banners, modals, and sticky overlays are stripped automatically unless `--keep-overlays` is passed.)

### Upload an existing local archive file

```bash
source-archiver upload ./archives/paper.pdf --proton-subdir "research/2026"
```

Always check the returned JSON for `sha256`, `archive_path`, `format`, and (when uploaded) `remote_path` / `public_url`.

---

## 2. Upload & Manage Images on Cloudinary (`cloudinary-uploader`)

Credentials are loaded from `CLOUDINARY_URL` (or `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`) via environment or `--env-file`.

### Single-file upload

```bash
cloudinary-uploader upload ./figure1.png \
  --folder "wiki/figures" \
  --tag "research" \
  --validate-url
```

### Batch / multi-file or directory upload

```bash
# Multiple explicit files
cloudinary-uploader upload img1.png img2.webp img3.jpg \
  --folder "wiki/figures" \
  --concurrency 4 \
  --validate-url

# Whole directory with extension filter
cloudinary-uploader upload ./exports/ \
  --recursive \
  --ext png,jpg,webp \
  --folder "wiki/figures" \
  --check-exists
```

### Inspect, list, download, or delete assets

```bash
cloudinary-uploader exists "wiki/figures/figure1"
cloudinary-uploader info "wiki/figures/figure1"
cloudinary-uploader list --prefix "wiki/figures/"
cloudinary-uploader download "wiki/figures/figure1" --output ./figure1.png
```

Never pass `--overwrite` or run `delete` without explicit confirmation from the user.
