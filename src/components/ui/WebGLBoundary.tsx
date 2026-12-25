import { Component, type ReactNode } from 'react'

/** Shows `fallback` if a 3D canvas throws (lost context, unsupported GPU, failed asset). */
export class WebGLBoundary extends Component<{ fallback: ReactNode; children: ReactNode }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  render() {
    return this.state.failed ? this.props.fallback : this.props.children
  }
}
