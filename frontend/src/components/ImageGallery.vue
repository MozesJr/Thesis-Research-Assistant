<template>
  <div class="row q-col-gutter-sm">
    <div v-for="img in images" :key="img.id" class="col-12 col-sm-6 col-md-4">
      <q-card flat bordered>
        <q-img
          :src="imageUrl(img)"
          :ratio="4 / 3"
          fit="contain"
          class="bg-grey-2"
        />
        <q-card-section class="q-pa-sm">
          <div class="text-caption text-grey-7">Halaman {{ img.page }}</div>
          <div v-if="img.caption" class="text-body2 q-mt-xs">
            {{ img.caption }}
          </div>
          <div v-else class="text-body2 text-grey-5 q-mt-xs">
            Belum ada caption.
          </div>
        </q-card-section>
      </q-card>
    </div>
  </div>
</template>

<script setup>
defineProps({
  images: { type: Array, default: () => [] },
  paperId: { type: String, required: true },
});

function imageUrl(img) {
  return `/storage/images/${img.file_path.split("/").slice(-2).join("/")}`;
}
</script>
