const dropZone = document.getElementById('video-drop');
const videoFileInput = document.getElementById('video-file');
const videoBtn = document.getElementById('video-btn');
const videoProgress = document.getElementById('video-progress');
const textInput = document.getElementById('text-input');
const textBtn = document.getElementById('text-btn');
const textProgress = document.getElementById('text-progress');

const videosList = document.getElementById('videos-list');
const notesList = document.getElementById('notes-list');
const modal = document.getElementById('modal');
const modalBody = document.getElementById('modal-body');
const closeBtn = document.querySelector('.close');

closeBtn.onclick = () => { modal.style.display = 'none'; };
window.onclick = (e) => { if (e.target === modal) modal.style.display = 'none'; };
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal.style.display === 'block') {
        modal.style.display = 'none';
    }
});

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});
dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
});
dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('video/')) {
        uploadVideo(file);
    }
});

videoBtn.addEventListener('click', () => videoFileInput.click());
videoFileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        uploadVideo(file);
    }
});

function uploadVideo(file) {
    const formData = new FormData();
    formData.append('file', file);
    const xhr = new XMLHttpRequest();
    xhr.open('POST', '/upload_video');
    xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
            const percent = (e.loaded / e.total) * 100;
            videoProgress.style.width = percent + '%';
        }
    });
    xhr.onload = () => {
        videoProgress.style.width = '0%';
        loadFiles();
    };
    xhr.send(formData);
}

textBtn.addEventListener('click', async () => {
    const text = textInput.value.trim();
    if (!text) return;
    textProgress.style.width = '100%';
    try {
        await fetch('/upload_text', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `text=${encodeURIComponent(text)}`
        });
        textInput.value = '';
        textProgress.style.width = '0%';
        loadFiles();
    } catch (e) {
        textProgress.style.width = '0%';
        console.error('Text upload failed');
    }
});

async function loadFiles() {
    try {
        const response = await fetch('/api/files');
        const files = await response.json();
        const videos = files.filter(f => f.type === 'video');
        const notes = files.filter(f => f.type === 'text');

        // Dynamic size: KB/MB
        const formatSize = (bytes) => {
            if (bytes > 1024 * 1024) return Math.round(bytes / 1024 / 1024) + ' MB';
            return Math.round(bytes / 1024) + ' KB';
        };

        videosList.innerHTML = videos.map(f => `
            <div class="file-card">
                <h4>${f.name}</h4>
                <span class="file-size">(${formatSize(f.size)})</span>
                <div class="btn-group">
                    <button class="small" onclick="showFile('${f.name}', '${f.type}')">▶ Play</button>
                    <button class="small" style="color:#f00" onclick="deleteFile('${f.name}')">🗑</button>
                </div>
            </div>
        `).join('');

        notesList.innerHTML = notes.map(f => `
            <div class="note-card">
                <h4>${f.name}</h4>
                <div class="preview">${f.preview}</div>
                <span class="file-size">(${formatSize(f.size)})</span>
                <div class="btn-group">
                    <button class="small" onclick="showFile('${f.name}', '${f.type}')">👁 Full</button>
                    <button class="small" style="color:#f00" onclick="deleteFile('${f.name}')">🗑</button>
                </div>
            </div>
        `).join('');
    } catch (e) {
        console.error('Load files failed');
    }
}

async function showFile(name, type) {
    try {
        if (type === 'text') {
            const res = await fetch(`/text/${name}`);
            if (!res.ok) throw new Error('Fetch failed');
            const data = await res.json();
            modalBody.innerHTML = `<pre>${data.content}</pre>`;
        } else {
            modalBody.innerHTML = `<video src="/uploads/${name}" controls autoplay muted playsinline></video>`;
        }
        modal.style.display = 'block';
    } catch (e) {
        modalBody.innerHTML = `<p style="color:#f00">Error loading: ${e.message}</p>`;
        modal.style.display = 'block';
    }
}

async function deleteFile(name) {
    if (!confirm(`Delete ${name}?`)) return;
    try {
        await fetch(`/delete/${name}`, { method: 'DELETE' });
        loadFiles();
    } catch (e) {
        alert('Delete failed');
    }
}

async function loadQR() {
    try {
        const res = await fetch('/api/ip');
        const data = await res.json();
        document.getElementById('ip-text').textContent = `http://${data.ip}:8000`;
    } catch {}
}
loadQR();
setInterval(loadQR, 30000);

// Init + auto-refresh
loadFiles();
setInterval(loadFiles, 3000);