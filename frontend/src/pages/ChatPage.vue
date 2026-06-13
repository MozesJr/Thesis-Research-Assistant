<template>
  <q-page padding class="column" style="height: calc(100vh - 100px)">
    <div class="text-h5 q-mb-md">Chat / QA Lintas Paper</div>

    <q-select
      v-model="scopedPaperId"
      :options="paperOptions"
      emit-value
      map-options
      clearable
      outlined
      dense
      label="Batasi ke paper tertentu (opsional)"
      class="q-mb-md"
      style="max-width: 400px"
    />

    <q-scroll-area class="col" ref="scrollArea">
      <div v-if="messages.length === 0" class="text-grey-6 text-center q-mt-xl">
        <q-icon name="forum" size="48px" />
        <div class="q-mt-sm">
          Tanyakan sesuatu lintas paper, misal:<br />
          "Paper mana yang menggunakan dataset CIFAR-10?"<br />
          "Bandingkan metode outlier detection di semua paper"
        </div>
      </div>
      <chat-message v-for="(msg, i) in messages" :key="i" :message="msg" />
      <div v-if="asking" class="text-grey-6 q-pa-md">
        <q-spinner-dots size="24px" /> Sedang berpikir...
      </div>
    </q-scroll-area>

    <q-separator class="q-my-md" />

    <q-input
      v-model="question"
      outlined
      placeholder="Tulis pertanyaan..."
      :disable="asking"
      @keyup.enter="askQuestion"
    >
      <template v-slot:after>
        <q-btn
          round
          color="primary"
          icon="send"
          :disable="!question.trim() || asking"
          :loading="asking"
          @click="askQuestion"
        />
      </template>
    </q-input>
  </q-page>
</template>

<script setup>
import { ref, onMounted, nextTick } from "vue";
import { useQuasar } from "quasar";
import { ChatAPI, PapersAPI } from "src/services/api";
import ChatMessage from "components/ChatMessage.vue";

const $q = useQuasar();

const messages = ref([]);
const question = ref("");
const asking = ref(false);
const scrollArea = ref(null);

const paperOptions = ref([]);
const scopedPaperId = ref(null);

async function fetchPaperOptions() {
  try {
    const res = await PapersAPI.list();
    paperOptions.value = res.data.map((p) => ({
      label: p.title || p.filename,
      value: p.id,
    }));
  } catch {
    // silent — chat still works without scope selector populated
  }
}

async function scrollToBottom() {
  await nextTick();
  const el = scrollArea.value?.getScrollTarget();
  if (el) el.scrollTop = el.scrollHeight;
}

async function askQuestion() {
  const q = question.value.trim();
  if (!q || asking.value) return;

  messages.value.push({ role: "user", text: q });
  question.value = "";
  asking.value = true;
  scrollToBottom();

  try {
    const res = await ChatAPI.ask(q, 6, scopedPaperId.value || null);
    messages.value.push({
      role: "assistant",
      text: res.data.answer,
      citations: res.data.citations,
    });
  } catch (err) {
    $q.notify({
      type: "negative",
      message: `Gagal mendapatkan jawaban: ${err?.response?.data?.detail || err.message}`,
    });
    messages.value.push({
      role: "assistant",
      text: "Maaf, terjadi kesalahan saat memproses pertanyaan.",
      citations: [],
    });
  } finally {
    asking.value = false;
    scrollToBottom();
  }
}

onMounted(fetchPaperOptions);
</script>
