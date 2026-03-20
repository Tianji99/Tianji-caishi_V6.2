<template>
  <main class="content-scroll">
    <div class="content-inner">
      <slot />
    </div>
  </main>
</template>

<script setup></script>

<style scoped>
.content-scroll {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
}
.content-inner {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}
</style>
