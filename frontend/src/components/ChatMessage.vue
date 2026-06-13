<template>
  <div
    class="q-mb-md"
    :class="isUser ? 'flex justify-end' : 'flex justify-start'"
  >
    <div
      :class="bubbleClass"
      class="q-pa-md rounded-borders"
      style="max-width: 80%"
    >
      <div class="text-body1" style="white-space: pre-wrap">
        {{ message.text }}
      </div>

      <div v-if="message.citations && message.citations.length" class="q-mt-sm">
        <div class="text-caption text-grey-7 q-mb-xs">Sumber:</div>
        <q-badge
          v-for="c in message.citations"
          :key="c.marker"
          color="blue-grey"
          class="q-mr-xs q-mb-xs citation-badge"
        >
          <q-tooltip
            >{{ c.title }} &mdash; Halaman {{ c.page }} ({{
              c.section
            }})</q-tooltip
          >
          [{{ c.marker }}] {{ truncate(c.title) }} (hal. {{ c.page }})
        </q-badge>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  message: { type: Object, required: true },
});

const isUser = computed(() => props.message.role === "user");

const bubbleClass = computed(() =>
  isUser.value ? "bg-primary text-white" : "bg-grey-2 text-dark",
);

function truncate(text, len = 30) {
  if (!text) return "";
  return text.length > len ? text.slice(0, len) + "…" : text;
}
</script>
