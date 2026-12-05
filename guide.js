const search = document.querySelector('#search');
const stories = Array.from(document.querySelectorAll('.story'));
const index = document.querySelector('.index-list');
const status = document.querySelector('#search-status');

function normalise(value) {
  return value.toLocaleLowerCase('en-GB').replaceAll('&', 'and').replace(/[’']/g, '');
}

function updateResults() {
  const terms = normalise(search.value).trim().split(/\s+/).filter(Boolean);
  let count = 0;
  stories.forEach((story, i) => {
    const matching = terms.every(term => normalise(story.textContent).includes(term));
    story.hidden = !matching;
    index.children[i].hidden = !matching;
    if (matching) count++;
  });
  status.textContent = !terms.length ? '' : count
    ? count + (count === 1 ? ' matching story' : ' matching stories')
    : 'No matching stories. Try a different borough or street.';
}

function showLinkedStory() {
  if (!location.hash || !search.value) return;
  const story = stories.find(entry => '#' + entry.id === location.hash);
  if (story?.hidden) {
    search.value = '';
    updateResults();
    story.scrollIntoView();
  }
}

document.querySelector('#search-tools').hidden = false;
search.addEventListener('input', updateResults);
window.addEventListener('hashchange', showLinkedStory);
showLinkedStory();

const repoLink = document.querySelector('#repo-link');
if (!repoLink.hasAttribute('href')) {
  const pagesHost = location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i);
  if (pagesHost) {
    const owner = pagesHost[1];
    const project = location.pathname.split('/').filter(Boolean)[0];
    const repo = project && project !== 'index.html' ? project : owner + '.github.io';
    repoLink.href = 'https://github.com/' + owner + '/' + encodeURIComponent(repo);
    repoLink.hidden = false;
  }
}
