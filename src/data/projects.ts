export type Project = {
  slug: string
  index: string
  category: string
  title: string
  tagline: string
  description: string
  points?: string[]
  stats?: { value: string; label: string }[]
  tech: string[]
  /** Base name in /public/media/projects (<name>-640.webp, -1280.webp and -1600.webp). */
  image: string
  imageAlt: string
  /** Optional second picture, shown in the expanded project row. */
  extraImage?: { image: string; imageAlt: string }
  link?: string
}

export const featured: Project[] = [
  {
    slug: 'erp',
    index: '01',
    category: 'Enterprise Platform',
    title: 'ERP Platform',
    tagline: 'with Integrated Attendance',
    description:
      'Company-wide ERP for a robotics R&D firm: a FastAPI backend with a React + TypeScript web app.',
    points: [
      'JWT login, RBAC, audit logs, notifications, MinIO file storage, Excel/PDF reports.',
      'HR & payroll, inventory, sales, finance, production & QA, projects and CRM modules.',
      'Intake API for attendance terminals: worker registration, punches and daily summaries become ERP employee and attendance records.',
    ],
    stats: [
      { value: '3,886', label: 'pytest tests' },
      { value: '14/16', label: 'roadmap phases' },
      { value: '7', label: 'modules' },
    ],
    tech: ['FastAPI', 'PostgreSQL', 'SQLAlchemy', 'Alembic', 'MinIO', 'React', 'TypeScript', 'Vite', 'Docker'],
    image: 'erp',
    imageAlt: 'Laptop on a wooden desk showing an ERP dashboard with orders, stock, production and attendance',
  },
  {
    slug: 'adsum',
    index: '02',
    category: 'Embedded Product',
    title: 'Adsum',
    tagline: 'Smart Attendance & Canteen Terminal',
    description:
      'Factory Act compliant, wall-mounted Raspberry Pi 5 terminal: workers punch in with an RFID card, the camera saves an audit photo for each punch, and canteen meals are recorded for payroll.',
    points: [
      'Rebuilt the legacy PyQt5 app as a FastAPI backend + React/TypeScript touch kiosk; card taps reach the screen instantly over WebSocket.',
      'Hardware abstraction layer with a real and a simulated driver for each peripheral (RFID, camera, RTC, LED, printer, audio), so the full punch flow runs on a laptop.',
      'Works offline and syncs punches to the ERP later.',
    ],
    stats: [
      { value: 'RFID', label: 'card + audit photo' },
      { value: 'Offline', label: 'syncs to ERP later' },
    ],
    tech: ['FastAPI', 'React', 'TypeScript', 'WebSocket', 'Raspberry Pi 5', 'RFID', 'systemd'],
    image: 'kiosk',
    imageAlt: 'Attendance terminal on a factory wall showing 08:57, a worker photo and the words Punch recorded',
  },
  {
    slug: 'control-panel',
    index: '03',
    category: 'Licensing Infrastructure',
    title: 'Control Panel',
    tagline: 'Unified customer, licence & device management',
    description:
      'Central server where the office onboards customers, issues and renews licences, and starts or stops devices for every product: Dairy POS, Attendance and the Trunnaa robot.',
    points: [
      'Device heartbeats secured with per-device licence keys (bcrypt-hashed) and an HMAC-signed offline lease so shops keep working offline.',
      'JWT admin login, paginated REST API and web dashboard.',
    ],
    stats: [{ value: 'Live', label: 'cp.aashman.in' }],
    tech: ['FastAPI (async)', 'PostgreSQL', 'asyncpg', 'SQLAlchemy', 'Alembic', 'JWT', 'pytest'],
    image: 'panel',
    imageAlt: 'Desk with a monitor showing the control panel: a list of devices with their licences and status',
    link: 'https://cp.aashman.in',
  },
  {
    slug: 'marathi-llm',
    index: '04',
    category: 'Research',
    title: 'Marathi LLM',
    tagline: 'GPT language model built from scratch',
    description:
      'A decoder-only Transformer (~23M parameters) in PyTorch with rotary position embeddings, causal self-attention and a 32k SentencePiece tokenizer trained on a cleaned Marathi corpus.',
    points: [
      'Full pipeline: data cleaning, tokenization, training with LR schedule and checkpoints on an RTX 4050 GPU.',
      'Evaluation and text generation, plus unit tests for model shapes and the causal mask.',
    ],
    stats: [
      { value: '~23M', label: 'parameters' },
      { value: '32k', label: 'token vocabulary' },
    ],
    tech: ['PyTorch', 'CUDA', 'SentencePiece', 'NumPy', 'pytest'],
    image: 'llm',
    imageAlt: 'Laptop at night showing model code, a training log, a loss curve and a generated Marathi sentence',
  },
]

export const selected: Project[] = [
  {
    slug: 'askcam',
    index: '01',
    category: 'Edge AI · Retrieval',
    title: 'AskCam',
    tagline: 'Search CCTV footage in plain English',
    description:
      'Type "person holding a coffee" or "red car near gate" and get matching snapshots with time, match score and a playable clip. Everything runs locally on Raspberry Pi 5 + Hailo-8, no cloud.',
    points: [
      'YOLOv8 detection on the Hailo NPU, ByteTrack tracking, best-crop selection, CLIP image embeddings.',
      'Vector search in PostgreSQL + pgvector; React dashboard with live view, visit stats and littering alerts.',
    ],
    tech: ['Hailo-8', 'YOLOv8', 'CLIP', 'ByteTrack', 'pgvector', 'FastAPI', 'React'],
    image: 'vision',
    imageAlt: 'Laptop showing camera clips found for “person holding a coffee”, next to a security camera and a small AI computer',
  },
  {
    slug: 'trunna',
    index: '02',
    category: 'Robotics · Vision',
    title: 'Weed Detection Laser Robot',
    tagline: 'TRUNNA vision system',
    description:
      'Trained YOLO models to tell weeds from crops on real field datasets, reaching 93% detection accuracy, then extended to one 17-class YOLOv8m segmentation model (crop + 16 Maharashtra weed species).',
    points: [
      'Exported to ONNX and compiled for the Hailo-8 for real-time inference on Raspberry Pi 5.',
      "Finds each weed's root, converts pixels to millimetres with ArUco marker calibration, and aims the laser.",
    ],
    tech: ['PyTorch', 'YOLOv8-seg', 'OpenCV', 'ONNX', 'Hailo DFC', 'Raspberry Pi 5'],
    image: 'trunna',
    imageAlt: 'Four-wheeled field robot aiming a red laser at a weed between two crop rows',
    extraImage: { image: 'robot', imageAlt: 'Test bench: laptop with crops and weeds outlined from above, next to a seed tray under a small camera' },
  },
  {
    slug: 'dairy-pos',
    index: '03',
    category: 'Commercial Product',
    title: 'Dairy POS',
    tagline: 'Offline-first billing for dairy shops',
    description:
      'Counter billing with cash, card, UPI, customer accounts, RFID customer cards and Quick Sell. PDF invoices and receipts in English and Marathi. Runs on the shop PC or Raspberry Pi without internet.',
    points: [
      'Shipped as a Debian package (systemd services) and a Windows installer.',
      'A licence agent checks in with the central Control Panel.',
    ],
    tech: ['Node.js', 'Express', 'React', 'SQLite', 'Chart.js', 'Python'],
    image: 'pos',
    imageAlt: 'Dairy shop counter with a billing screen, a printed receipt and an RFID customer card',
  },
  {
    slug: 'table-monitoring',
    index: '04',
    category: 'Edge AI · Hospitality',
    title: 'Table Monitoring',
    tagline: 'Real-time table status for cafes',
    description:
      'A Raspberry Pi 5 camera shows which tables are free, occupied, need service or dirty, and alerts staff when a table needs attention.',
    points: [
      'YOLOv8 on Hailo-8 counts people in table zones drawn in the browser; a state machine per table raises alerts without spam.',
      'A clean-table check compares each table with a reference image; a YAML scenario simulator tests the logic without a camera.',
    ],
    tech: ['Python', 'Hailo-8', 'YOLOv8', 'OpenCV', 'Picamera2', 'Raspberry Pi 5'],
    image: 'table',
    imageAlt: 'Laptop on a cafe counter showing tables marked free, occupied, needing service or dirty',
  },
  {
    slug: 'smart-mirror',
    index: '05',
    category: 'Computer Vision · Kiosk',
    title: 'Smart Mirror',
    tagline: 'Gesture-controlled display',
    description:
      'Touch-free smart mirror controlled by hand gestures. A Flask backend processes the camera feed with MediaPipe hand tracking and sends events over Socket.IO to a React kiosk interface, optimised for Raspberry Pi.',
    tech: ['Flask', 'React', 'MediaPipe', 'OpenCV', 'Socket.IO', 'NumPy'],
    image: 'mirror',
    imageAlt: 'Smart mirror with clock, weather and schedule; a person in front of it raises a hand',
  },
]
