/**
 * echarts 6 的 package.json exports 未提供 types 条件，
 * 在 moduleResolution=bundler 下 TypeScript 无法定位声明文件，
 * 这里补一个最小声明，覆盖本项目实际用到的 API。
 */
declare module 'echarts' {
  export interface ECharts {
    setOption(option: Record<string, unknown>): void
    resize(): void
    dispose(): void
  }

  interface LinearGradientStop {
    offset: number
    color: string
  }

  interface Graphic {
    LinearGradient: new (
      x: number,
      y: number,
      x2: number,
      y2: number,
      colorStops: LinearGradientStop[],
    ) => unknown
  }

  export const graphic: Graphic

  export function init(dom: HTMLElement): ECharts
}
