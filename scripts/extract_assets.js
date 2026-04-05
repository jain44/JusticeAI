import fs from 'fs';
import path from 'path';

const htmlPath = 'public/index.html';
if (!fs.existsSync(htmlPath)) {
    console.error('index.html not found in public/');
    process.exit(1);
}
const html = fs.readFileSync(htmlPath, 'utf8');

// Extract CSS
const styleRegex = /<style>([\s\S]*?)<\/style>/g;
let css = '';
let match;
while ((match = styleRegex.exec(html)) !== null) {
  css += match[1] + '\n';
}
fs.writeFileSync('public/css/style.css', css);

// Extract JS
const scriptRegex = /<script(?:\s+[^>]*)?>([\s\S]*?)<\/script>/g;
let js = '';
while ((match = scriptRegex.exec(html)) !== null) {
    if (match[0].includes('src=')) continue;
    js += match[1] + '\n';
}
fs.writeFileSync('public/js/index.js', js);

// Also extract theme and auth into separate files for sharing
// (I'll do this manually for better control)

// Cleanup HTML
let cleanHtml = html.replace(/<style>[\s\S]*?<\/style>/g, '');
cleanHtml = cleanHtml.replace('</head>', '  <link rel="stylesheet" href="css/style.css">\n</head>');
cleanHtml = cleanHtml.replace(/<script(?:\s+[^>]*)?>([\s\S]*?)<\/script>/g, (m) => {
    if (m.includes('src=')) return m;
    return '';
});
cleanHtml = cleanHtml.replace('</body>', '  <script type="module" src="js/index.js"></script>\n</body>');

fs.writeFileSync(htmlPath, cleanHtml);
console.log('Extraction complete.');
