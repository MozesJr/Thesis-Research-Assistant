<template>
  <q-page padding>
    <div class="text-h5 q-mb-md">Literature Review Generator</div>

    <div class="row q-col-gutter-md">
      <div class="col-12 col-md-4">
        <q-card flat bordered>
          <q-card-section>
            <div class="text-subtitle1">Pilih Paper</div>
          </q-card-section>
          <q-separator />
          <q-card-section style="max-height: 400px; overflow-y: auto">
            <div v-if="loadingPapers" class="text-grey-6">
              Memuat daftar paper...
            </div>
            <div v-else-if="papers.length === 0" class="text-grey-6">
              Belum ada paper.
            </div>
            <q-list v-else>
              <q-item v-for="p in papers" :key="p.id" tag="label" v-ripple>
                <q-item-section avatar>
                  <q-checkbox v-model="selectedIds" :val="p.id" />
                </q-item-section>
                <q-item-section>
                  <q-item-label>{{ p.title || p.filename }}</q-item-label>
                  <q-item-label caption>
                    <span v-if="p.authors?.length"
                      >{{ p.authors[0]
                      }}<span v-if="p.authors.length > 1"> et al.</span></span
                    >
                    <span v-if="p.year"> &middot; {{ p.year }}</span>
                  </q-item-label>
                </q-item-section>
              </q-item>
            </q-list>
          </q-card-section>
          <q-separator />
          <q-card-actions>
            <q-btn
              color="primary"
              label="Generate Literature Review"
              class="full-width"
              :disable="selectedIds.length === 0"
              :loading="generating"
              @click="generate"
            />
          </q-card-actions>
        </q-card>
      </div>

      <div class="col-12 col-md-8">
        <q-card flat bordered v-if="draft">
          <q-card-section class="row items-center">
            <div class="text-subtitle1">Draft Literature Review</div>
            <q-space />
            <q-btn
              flat
              dense
              icon="content_copy"
              label="Copy"
              @click="copyDraft"
            />
            <q-btn
              flat
              dense
              icon="download"
              label="Export .md"
              @click="exportDraft"
            />
          </q-card-section>

          <q-separator />

          <q-card-section v-if="missingIds.length" class="bg-orange-1">
            <q-icon name="warning" color="orange" class="q-mr-xs" />
            Beberapa paper tidak ditemukan dan dilewati:
            {{ missingIds.join(", ") }}
          </q-card-section>

          <q-card-section>
            <div class="text-caption text-grey-7 q-mb-sm">
              Paper yang digunakan:
            </div>
            <q-badge
              v-for="p in usedPapers"
              :key="p.id"
              color="blue-grey"
              class="q-mr-xs q-mb-xs"
            >
              {{ p.citation_key }}
            </q-badge>
          </q-card-section>

          <q-separator />

          <q-tabs
            v-model="viewTab"
            dense
            active-color="primary"
            indicator-color="primary"
            align="left"
          >
            <q-tab name="rendered" label="Preview" />
            <q-tab name="markdown" label="Markdown" />
          </q-tabs>

          <q-tab-panels v-model="viewTab" animated>
            <q-tab-panel name="rendered">
              <div class="markdown-rendered" v-html="renderedDraft"></div>
            </q-tab-panel>
            <q-tab-panel name="markdown">
              <pre class="markdown-preview">{{ draft }}</pre>
            </q-tab-panel>
          </q-tab-panels>
        </q-card>

        <q-card flat bordered v-else>
          <q-card-section class="text-grey-6 text-center q-py-xl">
            <q-icon name="article" size="48px" />
            <div class="q-mt-sm">
              Pilih satu atau lebih paper di sebelah kiri, lalu klik "Generate
              Literature Review" untuk membuat draft.
            </div>
          </q-card-section>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useQuasar, copyToClipboard } from "quasar";
import { PapersAPI, LiteratureReviewAPI } from "src/services/api";

const $q = useQuasar();

const papers = ref([]);
const loadingPapers = ref(true);
const selectedIds = ref([]);

const draft = ref("");
const usedPapers = ref([]);
const missingIds = ref([]);
const generating = ref(false);
const viewTab = ref("rendered");

async function fetchPapers() {
  loadingPapers.value = true;
  try {
    const res = await PapersAPI.list();
    papers.value = res.data;
  } catch (err) {
    $q.notify({
      type: "negative",
      message: `Gagal memuat daftar paper: ${err.message}`,
    });
  } finally {
    loadingPapers.value = false;
  }
}

async function generate() {
  generating.value = true;
  draft.value = "";
  try {
    const res = await LiteratureReviewAPI.generate(selectedIds.value);
    draft.value = res.data.draft;
    usedPapers.value = res.data.papers;
    missingIds.value = res.data.missing_paper_ids;
    viewTab.value = "rendered";
  } catch (err) {
    $q.notify({
      type: "negative",
      message: `Gagal generate: ${err?.response?.data?.detail || err.message}`,
    });
  } finally {
    generating.value = false;
  }
}

function copyDraft() {
  copyToClipboard(draft.value).then(() => {
    $q.notify({
      type: "positive",
      message: "Draft disalin ke clipboard.",
      timeout: 1500,
    });
  });
}

function exportDraft() {
  const blob = new Blob([draft.value], { type: "text/markdown" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "literature-review.md";
  a.click();
  URL.revokeObjectURL(url);
}

// Minimal markdown -> HTML rendering (headings, bold, lists, paragraphs)
// without pulling in an extra dependency.
const renderedDraft = computed(() => {
  if (!draft.value) return "";

  let html = draft.value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  html = html
    .replace(/^### (.*$)/gim, "<h4>$1</h4>")
    .replace(/^## (.*$)/gim, "<h3>$1</h3>")
    .replace(/^# (.*$)/gim, "<h2>$1</h2>")
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.*?)\*/g, "<em>$1</em>")
    .replace(/^- (.*$)/gim, "<li>$1</li>");

  html = html.replace(/(<li>.*<\/li>\n?)+/g, (match) => `<ul>${match}</ul>`);

  html = html
    .split(/\n\n+/)
    .map((block) => {
      const trimmed = block.trim();
      if (!trimmed) return "";
      if (/^<(h[2-4]|ul|li)/.test(trimmed)) return trimmed;
      return `<p>${trimmed.replace(/\n/g, "<br>")}</p>`;
    })
    .join("\n");

  return html;
});

onMounted(fetchPapers);
</script>
