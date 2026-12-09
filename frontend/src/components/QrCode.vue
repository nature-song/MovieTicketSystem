<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import QRCode from 'qrcode'

const props = defineProps<{
  /** 二维码内容 */
  value: string
  /** 输出边长（像素） */
  size?: number
}>()

const canvasRef = ref<HTMLCanvasElement | null>(null)

async function render() {
  if (!canvasRef.value || !props.value) {
    return
  }
  await QRCode.toCanvas(canvasRef.value, props.value, {
    width: props.size ?? 160,
    margin: 1,
    color: { dark: '#111827', light: '#ffffff' },
  })
}

onMounted(render)
watch(() => props.value, render)
</script>

<template>
  <canvas ref="canvasRef" class="rounded-md bg-white"></canvas>
</template>
