const startButton = document.getElementById('startButton');
const playPauseButton = document.getElementById('playPauseButton');
const resetButton = document.getElementById('resetButton');
const noteZone = document.getElementById('noteZone');
const scoreValue = document.getElementById('scoreValue');
const comboValue = document.getElementById('comboValue');
const songAudio = document.getElementById('songAudio');
const songName = document.getElementById('songName');
const noteButtons = document.querySelectorAll('.note-button');

const keys = ['ArrowLeft', 'ArrowDown', 'ArrowUp', 'ArrowRight'];
let notes = [];
let score = 0;
let combo = 0;
let active = false;
let spawnTimer = null;
let frameRequest = null;

function formatSongName(src) {
  return src ? src.replace(/^.*[\\/]/, '') : 'No song loaded yet.';
}

function updateStats() {
  scoreValue.textContent = score;
  comboValue.textContent = combo;
}

function createNote(key) {
  const note = document.createElement('div');
  note.classList.add('note');
  note.dataset.key = key;
  note.textContent = key === 'ArrowLeft' ? '←' : key === 'ArrowDown' ? '↓' : key === 'ArrowUp' ? '↑' : '→';
  note.style.top = '-90px';
  noteZone.appendChild(note);
  notes.push({ element: note, key, y: -90, hit: false });
}

function spawnNote() {
  if (!active) return;
  const nextKey = keys[Math.floor(Math.random() * keys.length)];
  createNote(nextKey);
}

function updateNotes() {
  const speed = 2.1;
  notes.forEach((note) => {
    note.y += speed;
    note.element.style.transform = `translateY(${note.y}px)`;
  });
  const hitThreshold = 120;
  notes = notes.filter((note) => {
    if (note.y > noteZone.clientHeight + 100) {
      if (!note.hit) {
        combo = 0;
      }
      note.element.remove();
      return false;
    }
    return true;
  });
}

function gameLoop() {
  updateNotes();
  frameRequest = requestAnimationFrame(gameLoop);
}

function hitNote(key) {
  const hitArea = 120;
  const closeNotes = notes.filter((note) => !note.hit && note.key === key && Math.abs(note.y - hitArea) < 40);
  if (closeNotes.length > 0) {
    const note = closeNotes[0];
    note.hit = true;
    note.element.classList.add('hit');
    note.element.style.opacity = '0.3';
    score += 100;
    combo += 1;
    updateStats();
    setTimeout(() => note.element.remove(), 120);
    notes = notes.filter((n) => n !== note);
  } else {
    combo = 0;
    updateStats();
  }
}

function setActiveButton(key, on) {
  noteButtons.forEach((button) => {
    if (button.dataset.key === key) {
      button.classList.toggle('active', on);
    }
  });
}

function toggleGame() {
  if (!active) {
    active = true;
    score = 0;
    combo = 0;
    updateStats();
    songAudio.play().catch(() => {});
    spawnTimer = setInterval(spawnNote, 900);
    gameLoop();
    startButton.textContent = 'Playing';
    playPauseButton.textContent = 'Pause';
  } else {
    active = false;
    clearInterval(spawnTimer);
    cancelAnimationFrame(frameRequest);
    songAudio.pause();
    startButton.textContent = 'Start Demo';
    playPauseButton.textContent = 'Play';
  }
}

function resetGame() {
  active = false;
  clearInterval(spawnTimer);
  cancelAnimationFrame(frameRequest);
  notes.forEach((note) => note.element.remove());
  notes = [];
  score = 0;
  combo = 0;
  updateStats();
  songAudio.pause();
  songAudio.currentTime = 0;
  startButton.textContent = 'Start Demo';
  playPauseButton.textContent = 'Play';
}

document.addEventListener('keydown', (event) => {
  if (!keys.includes(event.key)) return;
  setActiveButton(event.key, true);
  hitNote(event.key);
});

document.addEventListener('keyup', (event) => {
  if (!keys.includes(event.key)) return;
  setActiveButton(event.key, false);
});

noteButtons.forEach((button) => {
  button.addEventListener('mousedown', () => {
    const key = button.dataset.key;
    setActiveButton(key, true);
    hitNote(key);
  });
  button.addEventListener('mouseup', () => setActiveButton(button.dataset.key, false));
  button.addEventListener('mouseleave', () => setActiveButton(button.dataset.key, false));
});

startButton.addEventListener('click', () => toggleGame());
playPauseButton.addEventListener('click', () => toggleGame());
resetButton.addEventListener('click', () => resetGame());

songAudio.addEventListener('loadedmetadata', () => {
  songName.textContent = formatSongName(songAudio.src);
});
songAudio.addEventListener('error', () => {
  songName.textContent = 'song.mp3 not found. Add your song file to this folder.';
});

songName.textContent = formatSongName(songAudio.src);
