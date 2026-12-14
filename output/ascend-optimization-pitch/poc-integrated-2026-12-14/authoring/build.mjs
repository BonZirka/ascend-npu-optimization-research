import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {createRequire} from 'node:module';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';

const here=path.dirname(fileURLToPath(import.meta.url));
const moduleRoot=process.env.RUNTIME_NODE_MODULES,python=process.env.RUNTIME_PYTHON,skill=process.env.PRESENTATIONS_SKILL_DIR;
if(!moduleRoot||!python||!skill) throw new Error('Set RUNTIME_NODE_MODULES, RUNTIME_PYTHON and PRESENTATIONS_SKILL_DIR from the bundled dependencies.');
const req=createRequire(path.join(moduleRoot,'package.json'));
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const root=process.env.POC_BUILD_ROOT?path.resolve(process.env.POC_BUILD_ROOT):await fs.mkdtemp(path.join(os.tmpdir(),'ascend-poc-integrated-'));
const pitchRoot=process.env.POC_PITCH_ROOT?path.resolve(process.env.POC_PITCH_ROOT):path.resolve(here,'../..');
const base=path.join(pitchRoot,'ascend-optimization-technical.pptx');
const evidence=path.join(pitchRoot,'mvp-evidence','mvp-evidence.pptx');
await fs.mkdir(root,{recursive:true});
await fs.mkdir(path.join(root,'final'),{recursive:true});
await fs.mkdir(path.join(root,'.codex-finalizer'),{recursive:true});
const candidate=path.join(root,'candidate.pptx');
const reportPath=path.join(root,'assembly-report.json');
execFileSync(python,[path.join(here,'assemble_poc.py'),'--base',base,'--evidence',evidence,'--plan',path.join(here,'integration-plan.json'),'--output',candidate,'--report',reportPath,'--helper',path.join(pitchRoot,'authoring','archive-slides.py')],{stdio:'inherit'});
const report=JSON.parse(await fs.readFile(reportPath,'utf8'));
const final=path.join(root,'final','ascend-optimization-technical-poc.pptx');
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:final,explicitTotalSlideCount:report.total_slides,requiredNativeTableOwnerSlides:report.native_table_slides,requiredNativeChartOwnerSlides:report.native_chart_slides,pythonExecutable:python,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','15240000,8572500','--validate-heading-fit',...report.native_table_slides.flatMap(n=>['--require-native-table-slide',String(n)])],fontPolicy:{basis:'reference',families:['Arial','Courier New'],referencePath:base,referenceSha256:report.base_sha256},verifyArtifactToolImport:true,receiptPath:path.join(root,'.codex-finalizer','validation.json')});
if(process.env.POC_SKIP_PDF!=='1'){
 const soffice=process.env.RUNTIME_BIN_DIR?path.join(process.env.RUNTIME_BIN_DIR,'soffice'):'soffice';
 execFileSync(soffice,[`-env:UserInstallation=${pathToFileURL(path.join(root,'lo-profile')).href}`,'--headless','--convert-to','pdf','--outdir',path.join(root,'final'),final],{stdio:'inherit'});
}
console.log('Created the PoC-integrated presentation copy: '+path.join(root,'final'));
