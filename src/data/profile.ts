// Everything here comes from Prathmesh_Shinde_Resume.pdf.
// Fields marked PLACEHOLDER are not in the resume and must be filled in by hand.

export const profile = {
  firstName: 'Prathmesh',
  lastName: 'Shinde',
  fullName: 'Prathmesh Dipak Shinde',
  title: 'Full Stack Developer',
  subtitle: 'Java · Python · React | Edge AI & ML',
  heroRole: 'Full Stack · Edge AI Engineer',
  location: 'Vadgaon Bk., Pune',
  basedIn: 'Pune, India',
  email: 'prathmeshshinde167@gmail.com',
  // Web3Forms access key of the inbox that receives the contact form. It is meant to be public.
  // While it is empty, the form opens Gmail with the message filled in.
  formKey: '68ea08a8-6c2b-46aa-bf89-1ffb6f76deab' as string,
  availability: 'Available for full-time opportunities',
  focus: 'Full stack · Edge AI · Computer vision',
  resumeUrl: '/media/Prathmesh_Shinde_Resume.pdf',
  portrait: '/media/portrait.webp',
  // the same photo in three sizes: phone screens pack two to three pixels into each CSS pixel
  portraitSet: '/media/portrait.webp 433w, /media/portrait-650.webp 650w, /media/portrait-1086.webp 1086w',
  socials: [
    { label: 'GitHub', href: 'https://github.com/Prathmesh2712v', handle: 'Prathmesh2712v' },
    // PLACEHOLDER: LinkedIn is not in the resume. Its icon stays hidden until href is the real address and `placeholder` is removed.
    { label: 'LinkedIn', href: '#', handle: 'Add LinkedIn URL', placeholder: true },
    { label: 'Email', href: 'https://mail.google.com/mail/?view=cm&fs=1&to=prathmeshshinde167@gmail.com', handle: 'prathmeshshinde167@gmail.com' },
  ],
} as const

export const intro = {
  lead: 'Full Stack Developer with 2 years of experience building and shipping production software end to end.',
  body: [
    {
      text: 'Python (FastAPI) and Node.js backends, React + TypeScript frontends, PostgreSQL / SQLite databases, and deployment on Linux, Docker and Raspberry Pi.',
    },
    {
      text: 'Built a company-wide ERP platform with an integrated attendance system (3,886 automated tests), an offline-first Dairy POS sold to dairy shops, and its licence Control Panel.',
    },
    {
      text: 'On the AI side, I run real-time computer vision on the Hailo-8 AI accelerator (YOLOv8, CLIP, ByteTrack) and trained weed-detection models to 93% accuracy.',
    },
  ],
}

export const stack = [
  'FastAPI', 'React', 'TypeScript', 'PostgreSQL', 'pgvector', 'YOLOv8', 'CLIP', 'ByteTrack', 'Hailo-8',
  'Raspberry Pi 5', 'Node.js', 'Docker', 'Python', 'SQLite', 'PyTorch', 'OpenCV', 'MediaPipe', 'ONNX',
  'JavaScript', 'Flask', 'WebSocket', 'Transformers', 'MinIO', 'SQLAlchemy', 'systemd', 'Java',
]

export const skills: { group: string; items: string[] }[] = [
  { group: 'Languages', items: ['Java', 'Python', 'JavaScript', 'TypeScript', 'SQL', 'HTML', 'CSS'] },
  {
    group: 'Backend',
    items: ['FastAPI', 'Node.js', 'Express', 'Flask', 'REST APIs', 'WebSocket', 'SQLAlchemy', 'Alembic', 'JWT'],
  },
  { group: 'Frontend', items: ['React.js', 'Vite', 'Chart.js'] },
  { group: 'Databases', items: ['PostgreSQL', 'pgvector', 'MySQL', 'SQLite', 'MinIO (object storage)'] },
  {
    group: 'AI / ML',
    items: ['PyTorch', 'Ultralytics YOLOv8', 'CLIP', 'ByteTrack', 'OpenCV', 'MediaPipe', 'NumPy', 'ONNX', 'Hailo-8', 'Transformers', 'SentencePiece'],
  },
  {
    group: 'Embedded & IoT',
    items: ['Raspberry Pi 5', 'Hailo AI HAT+', 'Picamera2', 'RFID'],
  },
  {
    group: 'DevOps & Tools',
    items: ['Git', 'Linux', 'Docker', 'Docker Compose', 'systemd', 'Apache Server', 'pytest'],
  },
]

export const experience = [
  {
    role: 'Software Developer',
    company: 'Ashman Technicals Pvt. Ltd.',
    place: 'Pune',
    period: '2 Years',
    points: [
      'Developed a modular ERP platform (FastAPI, PostgreSQL, React + TypeScript) covering HR, inventory, sales, finance, production, projects and CRM; delivered 14 of 16 roadmap phases with 3,886 passing automated tests.',
      'Integrated an attendance system into the ERP: punches from RFID attendance terminals become ERP attendance records, with lateness, overtime and half-day rules.',
      'Built and shipped the Dairy POS, a commercial offline-first billing and shop management product installed on shop PCs and Raspberry Pi, licensed through a central Control Panel that I built (live at cp.aashman.in).',
      'Re-architected the attendance terminal firmware from a PyQt5 monolith into FastAPI + React with a hardware abstraction layer.',
      'Deployed real-time computer vision on Raspberry Pi 5 + Hailo-8 (26 TOPS) for CCTV search, table monitoring and laser weeding (YOLO, 93% accuracy); shipped apps on Linux with systemd, Docker and Apache.',
    ],
  },
]

export const education = [
  { degree: 'Bachelor of Computer Application', school: 'Mudhoji College, Phaltan – Shivaji University, Kolhapur', period: 'Aug 2021 – May 2024' },
  { degree: 'Higher Secondary Certificate (HSC)', school: 'Malojiraje Junior College, Lonand', period: 'June 2019 – Mar 2021' },
]

export const certifications = ['Full Stack Development – Seed Infotech']
export const hobbies = ['Cricket', 'Reading', 'Travelling', 'Gym']
