// Blog infrastructure only. Posts live in src/blog/*.md; `draft: true` keeps a post out of the build.
const files = import.meta.glob('../blog/*.md', { eager: true });
const posts = Object.entries(files)
  .map(([f, m]) => ({ slug: f.split('/').pop().replace(/\.md$/, ''), ...m.frontmatter, Content: m.Content }))
  .filter((p) => !p.draft)
  .sort((a, b) => String(b.date).localeCompare(String(a.date)));
export default posts;
