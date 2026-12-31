import path from 'node:path';
import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const [plan,source,dest]=process.argv.slice(2);
const {SKILL_DIR,RUNTIME_PYTHON}=process.env;
if (!SKILL_DIR || !RUNTIME_PYTHON || !plan || !source || !dest) throw Error('Set SKILL_DIR and RUNTIME_PYTHON; pass plan.json draft.pptx final.pptx');
const doc=JSON.parse((await fs.readFile(plan,'utf8')).replace(/^\uFEFF/,''));
const tool=name=>path.join(SKILL_DIR,'container_tools',name);
const {finalizePresentation}=await import(pathToFileURL(tool('artifact_tool_utils.mjs')).href);
const finalPath=path.resolve(dest), candidatePath=path.resolve(source);
await fs.mkdir(path.dirname(finalPath),{recursive:true});
const result=await finalizePresentation({
 workspaceDir:process.cwd(),candidatePath,finalPath,
 pythonExecutable:RUNTIME_PYTHON,explicitTotalSlideCount:doc.pages.length,
 integrityValidatorPath:tool('inspect_presentation_package_integrity.py'),
 layoutValidatorPath:tool('inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu',[doc.width,doc.height].map(n=>Math.round(n*9525)).join(','),'--validate-bullet-geometry'],
 requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],
 fontPolicy:{basis:'design',families:[doc.font||'Microsoft YaHei']},
 verifyArtifactToolImport:true,receiptPath:candidatePath+'.validation.json'
});
console.log(finalPath);

