// Production dist only. Isolated localhost fixture, no HMR or live backend access.
import {defineConfig} from 'vite';
import {Agent} from 'node:http';
// http-proxy otherwise sends Connection: close for each request. Reuse at most
// two upstream HTTP connections instead of churning Windows ephemeral ports.
const fixtureAgent=new Agent({keepAlive:true,maxSockets:2,maxFreeSockets:2});
export default defineConfig({preview:{host:'127.0.0.1',port:5192,strictPort:true,proxy:{
  '/api':{target:'http://127.0.0.1:8021',ws:true,agent:fixtureAgent},
  '/__games_test__':{target:'http://127.0.0.1:8021',agent:fixtureAgent},
}}});
