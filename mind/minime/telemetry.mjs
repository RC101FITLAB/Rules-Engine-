// Install in the same thread as Model.step. With a worker, post the events
// to the UI and pass received messages into a UI-side bridge's publish().
export function createMindTelemetry() {
  const listeners=new Set();
  function publish(event){for(const listener of listeners)listener(event);}
  return {
    subscribe(listener){listeners.add(listener);return ()=>listeners.delete(listener);},
    publish,
    layerTap(model,existingTap){
      return (layer,residual,heads,fire)=>{
        existingTap?.(layer,residual,heads,fire);
        const weights=model.layers[layer].q;
        publish({type:'layer',layer,fire,weight:weights.q[0]*weights.sc[0],tensor:'self_attn.q_proj.weight',row:0,column:0});
      };
    },
    token(id,text){publish({type:'token',id,text});},
    memory(slot,value){publish({type:'memory',slot,value});}
  };
}
