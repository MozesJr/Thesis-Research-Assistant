<template>
  <q-dialog v-model="show" persistent>
    <q-card style="min-width: 400px">
      <q-card-section class="row items-center">
        <div class="text-h6">Upload Paper PDF</div>
        <q-space />
        <q-btn
          icon="close"
          flat
          round
          dense
          v-close-popup
          :disable="uploading"
        />
      </q-card-section>

      <q-card-section>
        <q-file
          v-model="file"
          label="Pilih file PDF"
          accept="application/pdf"
          outlined
          :disable="uploading"
        >
          <template v-slot:prepend>
            <q-icon name="picture_as_pdf" />
          </template>
        </q-file>

        <div v-if="uploading" class="q-mt-md">
          <div class="text-caption q-mb-xs">{{ statusText }}</div>
          <q-linear-progress
            :value="progress / 100"
            color="primary"
            rounded
            size="10px"
          />
          <div class="text-caption text-right q-mt-xs">{{ progress }}%</div>
        </div>
      </q-card-section>

      <q-card-actions align="right">
        <q-btn flat label="Batal" v-close-popup :disable="uploading" />
        <q-btn
          color="primary"
          label="Upload & Process"
          :disable="!file || uploading"
          :loading="uploading"
          @click="doUpload"
        />
      </q-card-actions>
    </q-card>
  </q-dialog>
</template>

<script setup>
import { ref } from "vue";
import { useQuasar } from "quasar";
import { PapersAPI } from "src/services/api";

const emit = defineEmits(["uploaded"]);

const $q = useQuasar();
const show = ref(false);
const file = ref(null);
const uploading = ref(false);
const progress = ref(0);
const statusText = ref("");

function open() {
  file.value = null;
  progress.value = 0;
  uploading.value = false;
  show.value = true;
}

async function doUpload() {
  if (!file.value) return;

  uploading.value = true;
  progress.value = 0;
  statusText.value = "Mengunggah file...";

  try {
    const res = await PapersAPI.upload(file.value, (pct) => {
      progress.value = pct;
      if (pct >= 100) {
        statusText.value =
          "Memproses (extract, chunking, embedding, metadata)... ini bisa memakan waktu";
      }
    });

    $q.notify({
      type: "positive",
      message: `Paper "${res.data.filename}" berhasil diproses (${res.data.num_pages} halaman, ${res.data.num_chunks} chunks, ${res.data.num_images} gambar).`,
    });

    show.value = false;
    emit("uploaded");
  } catch (err) {
    $q.notify({
      type: "negative",
      message: `Upload gagal: ${err?.response?.data?.detail || err.message}`,
    });
  } finally {
    uploading.value = false;
  }
}

defineExpose({ open });
</script>
