// frontend/script.js
let projectId = null;

// Создаём новый проект в БД
async function createProject() {
  const response = await fetch('/api/projects', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title: 'Новый проект' })
  });
  const data = await response.json();
  projectId = data.id;
  return data;
}

// Добавляем карточку на фронтенде
function addProjectCard(project) {
  const canvas = document.getElementById('canvas');
  const card = document.createElement('div');
  card.className = 'project-card';
  card.innerHTML = `<h3>${project.title}</h3><p>ID: ${project.id}</p>`;
  canvas.appendChild(card);
}

// Обработчик кнопки
document.getElementById('add-project').addEventListener('click', async () => {
  const project = await createProject();
  addProjectCard(project);
});