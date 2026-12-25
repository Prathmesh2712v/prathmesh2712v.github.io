export type Capability = {
  id: string
  title: string
  summary: string
  proof: string
  tools: string[]
}

// Summaries are drawn from resume work only.
export const capabilities: Capability[] = [
  {
    id: '01',
    title: 'Software Engineering',
    summary:
      'End-to-end products: FastAPI and Node.js backends, React + TypeScript frontends, PostgreSQL and SQLite databases, deployed on Linux, Docker and Raspberry Pi.',
    proof: 'Company-wide ERP · 14 of 16 roadmap phases · 3,886 passing tests',
    tools: ['FastAPI', 'Node.js', 'React', 'TypeScript', 'PostgreSQL', 'Docker'],
  },
  {
    id: '02',
    title: 'AI & Computer Vision',
    summary:
      'Real-time detection, tracking and retrieval at the edge: YOLOv8 on the Hailo NPU, ByteTrack, CLIP embeddings with pgvector search, and segmentation models trained on real field data.',
    proof: 'AskCam CCTV search · table monitoring · 93% weed detection',
    tools: ['YOLOv8', 'CLIP', 'ByteTrack', 'PyTorch', 'OpenCV', 'ONNX', 'Hailo-8'],
  },
  {
    id: '03',
    title: 'Robotics',
    summary:
      'Vision systems that drive actuators: finding each weed root, converting pixels to millimetres with ArUco calibration, and aiming a laser for the TRUNNA weed remover robot.',
    proof: '17-class YOLOv8m-seg · crop + 16 Maharashtra weed species',
    tools: ['YOLOv8-seg', 'ArUco', 'OpenCV', 'Raspberry Pi 5'],
  },
  {
    id: '04',
    title: 'IoT & Connected Devices',
    summary:
      'Devices that work offline and sync later: attendance terminals pushing punches to the ERP, licence agents checking in with a central Control Panel through signed heartbeats.',
    proof: 'HMAC-signed offline leases · per-device bcrypt keys · WebSocket kiosks',
    tools: ['WebSocket', 'FastAPI', 'JWT', 'systemd', 'Debian packaging'],
  },
  {
    id: '05',
    title: 'Embedded Systems',
    summary:
      'Hardware abstraction layers with real and simulated drivers for RFID, camera, RTC, LED, printer and audio, so a full device flow runs on a laptop with no hardware attached.',
    proof: 'Wall-mounted attendance terminal · Raspberry Pi 5 · Hailo AI HAT+',
    tools: ['Raspberry Pi 5', 'Hailo AI HAT+', 'RFID', 'Picamera2'],
  },
]
