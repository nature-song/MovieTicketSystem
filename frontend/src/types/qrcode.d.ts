/**
 * qrcode 包未内置类型声明，这里补一个最小声明。
 */
declare module 'qrcode' {
  interface QrCodeOptions {
    width?: number
    margin?: number
    color?: { dark?: string; light?: string }
  }

  export function toCanvas(
    canvas: HTMLCanvasElement,
    text: string,
    options?: QrCodeOptions,
  ): Promise<void>
}
