const path = require('node:path');
const fs = require('node:fs');
const root = path.resolve(__dirname, '../work/lang/node_modules');
const {createWorker, PSM} = require(path.join(root, 'tesseract.js'));
async function main(folder) {
  const reads = {};
  for (const lang of ['ukr','fra','deu','spa']) {
    const worker = await createWorker(lang, 1, {
      langPath: path.join(root,'@tesseract.js-data',lang,'4.0.0_best_int'),
      cacheMethod:'none'
    });
    try {
      await worker.setParameters({tessedit_pageseg_mode: PSM.SINGLE_LINE});
      for (const file of fs.readdirSync(folder).filter(f => f.startsWith(lang))) {
        const {data} = await worker.recognize(path.join(folder,file));
        reads[file.slice(0,-4)] = data.text.replace(/\n$/, '');
      }
    } finally { await worker.terminate(); }
  }
  fs.writeFileSync(path.join(folder,'results.json'), JSON.stringify(reads));
}
main(process.argv[2]).catch(e => {console.error(e); process.exitCode = 1;});
