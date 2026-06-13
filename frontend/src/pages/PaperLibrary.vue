<template>
  <q-page padding>
    <div class="row items-center q-mb-md">
      <div class="text-h5">Paper Library</div>
      <q-space />
      <q-btn
        color="primary"
        icon="upload_file"
        label="Upload Paper"
        @click="uploadDialog.open()"
      />
    </div>

    <q-banner
      v-if="!loading && papers.length === 0"
      class="bg-grey-2 text-grey-8"
    >
      <template v-slot:avatar>
        <q-icon name="info" color="grey-6" />
      </template>
      Belum ada paper yang di-upload. Klik "Upload Paper" untuk mulai.
    </q-banner>

    <div v-if="loading" class="row q-col-gutter-md">
      <div v-for="n in 4" :key="n" class="col-12 col-sm-6 col-md-4 col-lg-3">
        <q-skeleton height="280px" />
      </div>
    </div>

    <div v-else class="row q-col-gutter-md">
      <div
        v-for="paper in papers"
        :key="paper.id"
        class="col-12 col-sm-6 col-md-4 col-lg-3"
      >
        <paper-card :paper="paper" @delete="onDelete" />
      </div>
    </div>

    <upload-dialog ref="uploadDialog" @uploaded="fetchPapers" />
  </q-page>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useQuasar } from "quasar";
import { PapersAPI } from "src/services/api";
import PaperCard from "components/PaperCard.vue";
import UploadDialog from "components/UploadDialog.vue";

const $q = useQuasar();
const papers = ref([]);
const loading = ref(true);
const uploadDialog = ref(null);

async function fetchPapers() {
  loading.value = true;
  try {
    const res = await PapersAPI.list();
    papers.value = res.data;
  } catch (err) {
    $q.notify({
      type: "negative",
      message: `Gagal memuat paper: ${err.message}`,
    });
  } finally {
    loading.value = false;
  }
}

async function onDelete(paperId) {
  $q.dialog({
    title: "Hapus Paper",
    message:
      "Yakin ingin menghapus paper ini? Tindakan ini tidak bisa dibatalkan.",
    cancel: true,
    persistent: true,
  }).onOk(async () => {
    try {
      await PapersAPI.remove(paperId);
      $q.notify({ type: "positive", message: "Paper berhasil dihapus." });
      fetchPapers();
    } catch (err) {
      $q.notify({
        type: "negative",
        message: `Gagal menghapus: ${err?.response?.data?.detail || err.message}`,
      });
    }
  });
}

onMounted(fetchPapers);
</script>
