const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('builderApp', {
  onTop: on => ipcRenderer.invoke('on-top', on),
  version: () => ipcRenderer.invoke('version'),
  loaded: () => ipcRenderer.send('loaded'),
  onUpdate: f => ipcRenderer.on('update', (e, u) => f(u)),
  useUpdate: () => ipcRenderer.send('use-update'),
});
