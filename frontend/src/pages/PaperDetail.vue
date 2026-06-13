<template>
  <q-page padding>
    <q-btn
      flat
      icon="arrow_back"
      label="Kembali ke Library"
      to="/library"
      class="q-mb-md"
    />

    <div v-if="loading" class="row q-col-gutter-md">
      <div class="col-12"><q-skeleton height="60px" /></div>
      <div class="col-12"><q-skeleton height="200px" /></div>
    </div>

    <div v-else-if="paper">
      <div class="text-h5">{{ paper.title || paper.filename }}</div>
      <div class="text-subtitle2 text-grey-7 q-mt-xs">
        <span v-if="paper.authors && paper.authors.length">{{
          paper.authors.join(", ")
        }}</span>
        <span v-if="paper.year"> &middot; {{ paper.year }}</span>
      </div>
      <q-badge :color="statusColor" class="q-mt-sm">{{ paper.status }}</q-badge>

      <q-separator class="q-my-md" />

      <q-tabs
        v-model="tab"
        dense
        class="text-grey"
        active-color="primary"
        indicator-color="primary"
        align="left"
      >
        <q-tab name="overview" label="Overview" />
        <q-tab name="images" :label="`Gambar (${paper.images?.length || 0})`" />
      </q-tabs>

      <q-tab-panels v-model="tab" animated>
        <q-tab-panel name="overview">
          <div class="text-subtitle1 q-mt-sm">Summary</div>
          <p class="text-body1">{{ paper.summary || "—" }}</p>

          <div class="text-subtitle1 q-mt-md">Abstract</div>
          <p class="text-body2">{{ paper.abstract || "—" }}</p>

          <div class="row q-col-gutter-md q-mt-sm">
            <div class="col-12 col-md-4">
              <div class="text-subtitle2">Methods</div>
              <p class="text-body2">{{ paper.methods || "—" }}</p>
            </div>
            <div class="col-12 col-md-4">
              <div class="text-subtitle2">Dataset</div>
              <p class="text-body2">{{ paper.dataset || "—" }}</p>
            </div>
            <div class="col-12 col-md-4">
              <div class="text-subtitle2">Key Findings</div>
              <p class="text-body2">{{ paper.key_findings || "—" }}</p>
            </div>
          </div>

          <div class="text-caption text-grey-6 q-mt-md">
            {{ paper.num_pages || 0 }} halaman &middot;
            {{ paper.num_chunks || 0 }} chunks &middot;
            {{ paper.num_images || 0 }} gambar
          </div>
        </q-tab-panel>

        <q-tab-panel name="images">
          <image-gallery
            v-if="paper.images?.length"
            :images="paper.images"
            :paper-id="paper.id"
          />
          <div v-else class="text-grey-6">
            Tidak ada gambar yang diekstrak dari paper ini.
          </div>
        </q-tab-panel>
      </q-tab-panels>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { useRoute } from "vue-router";
import { useQuasar } from "quasar";
import { PapersAPI } from "src/services/api";
import ImageGallery from "components/ImageGallery.vue";

const route = useRoute();
const $q = useQuasar();

const paper = ref(null);
const loading = ref(true);
const tab = ref("overview");

const statusColor = computed(() => {
  const map = {
    uploaded: "grey",
    processing: "orange",
    indexed: "blue",
    metadata_extracted: "positive",
    failed: "negative",
  };
  return map[paper.value?.status] || "grey";
});

async function fetchDetail() {
  loading.value = true;
  try {
    const res = await PapersAPI.detail(route.params.id);
    paper.value = res.data;
  } catch (err) {
    $q.notify({
      type: "negative",
      message: `Gagal memuat detail: ${err.message}`,
    });
  } finally {
    loading.value = false;
  }
}

onMounted(fetchDetail);
</script>
