<template>
  <q-card class="full-height column">
    <q-img
      v-if="thumbnailUrl"
      :src="thumbnailUrl"
      :ratio="16 / 9"
      fit="contain"
      class="bg-grey-2"
    />
    <div v-else class="bg-grey-3 flex flex-center" style="height: 140px">
      <q-icon name="description" size="48px" color="grey-6" />
    </div>

    <q-card-section class="col">
      <div class="text-subtitle1 text-weight-medium" style="min-height: 2.6em">
        {{ paper.title || paper.filename }}
      </div>

      <div class="text-caption text-grey-7 q-mt-xs">
        <span v-if="authorsText">{{ authorsText }}</span>
        <span v-if="paper.year"> &middot; {{ paper.year }}</span>
      </div>

      <q-badge :color="statusColor" class="q-mt-sm">{{ paper.status }}</q-badge>

      <div
        v-if="paper.summary"
        class="text-body2 text-grey-8 q-mt-sm summary-clamp"
      >
        {{ paper.summary }}
      </div>
      <div v-else class="text-body2 text-grey-5 q-mt-sm">
        Belum ada summary.
      </div>

      <div class="text-caption text-grey-6 q-mt-sm">
        {{ paper.num_pages || 0 }} hal &middot;
        {{ paper.num_chunks || 0 }} chunks &middot;
        {{ paper.num_images || 0 }} gambar
      </div>
    </q-card-section>

    <q-card-actions align="right">
      <q-btn
        flat
        dense
        color="negative"
        icon="delete"
        @click="$emit('delete', paper.id)"
      />
      <q-btn
        flat
        dense
        color="primary"
        label="Detail"
        :to="`/paper/${paper.id}`"
      />
    </q-card-actions>
  </q-card>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  paper: { type: Object, required: true },
});

defineEmits(["delete"]);

const authorsText = computed(() => {
  const authors = props.paper.authors || [];
  if (!authors.length) return "";
  if (authors.length <= 2) return authors.join(", ");
  return `${authors[0]} et al.`;
});

const thumbnailUrl = computed(() => {
  const images = props.paper.images;
  if (images && images.length) {
    return `/storage/images/${props.paper.id}/${images[0].file_path.split("/").pop()}`;
  }
  return null;
});

const statusColor = computed(() => {
  const map = {
    uploaded: "grey",
    processing: "orange",
    indexed: "blue",
    metadata_extracted: "positive",
    failed: "negative",
  };
  return map[props.paper.status] || "grey";
});
</script>
