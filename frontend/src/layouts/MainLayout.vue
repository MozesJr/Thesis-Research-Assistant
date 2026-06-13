<template>
  <q-layout view="lHh Lpr lFf">
    <q-header elevated class="bg-primary text-white">
      <q-toolbar>
        <q-toolbar-title>
          <q-icon name="science" class="q-mr-sm" />
          Thesis Research Assistant
          <span class="text-caption q-ml-sm text-grey-3"
            >AM-RAG / RAG / Outlier Detection</span
          >
        </q-toolbar-title>
      </q-toolbar>

      <q-tabs
        align="left"
        class="bg-primary text-white"
        indicator-color="white"
      >
        <q-route-tab to="/library" label="Paper Library" icon="library_books" />
        <q-route-tab to="/chat" label="Chat / QA" icon="forum" />
        <q-route-tab
          to="/literature-review"
          label="Literature Review"
          icon="article"
        />
      </q-tabs>
    </q-header>

    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<script setup></script>
