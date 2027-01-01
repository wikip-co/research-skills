# Source Archival & Media Uploads Reference

## 1. Immutable Source Archival (`source-archiver`)

### Multi-tier capture (PDF → HTML → optional Proton Drive upload)

```bash
source-archiver capture "$URL" \
  --output-dir "${SOURCE_ARCHIVE_DIR:-./archives}" \
  ${DOI:+--doi "$DOI"} \
  ${TITLE:+--title "$TITLE"}
```

Useful flags:
- `--pdf-url <url>` (repeatable) — pass known PDF URLs directly (e.g. `citation_pdf_url` from `scholar-scraper`)
- `--unpaywall-email <email>` — enable Unpaywall OA PDF discovery
- `--tiers <list>` — override capture tier order
- `--upload-proton` — upload archived artifact to Proton Drive (`--proton-root`, `--proton-subdir`, `--proton-cli`, or `--env-file`)
- `--no-public-url` — skip generating a public viewer link on Proton Drive

### Dry-run PDF candidate discovery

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
*(Cookie banners, modals, and sticky overlays are stripped automatically unless `--keep-overlays` is passed.)*

### Upload an existing local archive file

```bash
source-archiver upload ./archives/paper.pdf --proton-subdir "research/2026"
```

Verify `sha256`, `archive_path`, `format`, and (when uploaded) `remote_path` / `public_url` in the JSON result.

---

## 2. Cloudinary Media Uploads (`cloudinary-uploader`)

Credentials are loaded from `CLOUDINARY_URL` (or `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`) via environment or `--env-file`.

```bash
# Single file (optional --public-id + --check-exists; --check-exists requires --public-id and single-file mode)
cloudinary-uploader upload ./figure1.png \
  --folder "wiki/figures" \
  --public-id "figure1" \
  --check-exists \
  --tag "research" \
  --validate-url

# Batch multiple files
cloudinary-uploader upload img1.png img2.webp img3.jpg \
  --folder "wiki/figures" \
  --concurrency 4 \
  --validate-url

# Batch directory with extension filter (do not pass --check-exists on directory/batch uploads)
cloudinary-uploader upload ./exports/ \
  --recursive \
  --ext png,jpg,webp \
  --folder "wiki/figures" \
  --validate-url

# Inspect, list, or download
cloudinary-uploader exists "wiki/figures/figure1"
cloudinary-uploader info "wiki/figures/figure1"
cloudinary-uploader list --prefix "wiki/figures/"
cloudinary-uploader download "wiki/figures/figure1" --output ./figure1.png
```

Never pass `--overwrite` or run `delete` without explicit confirmation from the user.
