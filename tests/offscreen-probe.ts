// Browser-side W01 test. Node strips type annotations before Playwright evaluates it.
async (source: string) => {
    if(!navigator.gpu) return {status:'ENV_BLOCKED',reason:'navigator.gpu unavailable'};
    const adapter=await navigator.gpu.requestAdapter();if(!adapter)return {status:'ENV_BLOCKED',reason:'no adapter'};
    const d=await adapter.requestDevice();d.pushErrorScope('validation');
    const shader=d.createShaderModule({code:source});
    const info=await shader.getCompilationInfo();if(info.messages.some(x=>x.type==='error'))return {status:'FAIL',reason:'WGSL compilation'};
    const pipeline=await d.createRenderPipelineAsync({layout:'auto',vertex:{module:shader,entryPoint:'vs'},fragment:{module:shader,entryPoint:'fs',targets:[{format:'rgba8unorm'}]}});
    const tex=d.createTexture({size:[64,64],format:'rgba8unorm',usage:GPUTextureUsage.RENDER_ATTACHMENT});
    const e=d.createCommandEncoder(),pass=e.beginRenderPass({colorAttachments:[{view:tex.createView(),loadOp:'clear',storeOp:'store',clearValue:{r:0,g:0,b:0,a:1}}]});pass.setPipeline(pipeline);pass.draw(3);pass.end();d.queue.submit([e.finish()]);
    const error=await d.popErrorScope(); await d.queue.onSubmittedWorkDone();tex.destroy();d.destroy();
    return {status:error?'FAIL':'PASS',validationError:error?.message??null,drawCalls:1,vertices:3,physicalGPU:'NOT_VERIFIED',pixels:'NOT_READ',presentation:'NOT_RUN',adapter:adapter.info?.description??'unreported'};
   }
