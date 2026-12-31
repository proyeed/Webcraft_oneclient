"""PX1: write a workerd config that runs the Worker locally (the same runtime Cloudflare deploys).
usage: python mkconfig.py <worker.js> <port> real|mock <out.capnp>
real: outbound fetch goes to the internet (real Polyfrost / Microsoft hosts).
mock: outbound fetch goes to mock-upstream.js (whole sign-in and WebSocket path without an account)."""
import sys, os
worker, port, mode, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
here = os.path.dirname(os.path.abspath(out))
rel = lambda p: os.path.relpath(os.path.abspath(p), here).replace('\\', '/')
outbound = 'internet' if mode == 'real' else 'mock'
cfg = f'''using Workerd = import "/workerd/workerd.capnp";
const config :Workerd.Config = (
  services = [
    (name = "main", worker = .px1),
    (name = "mock", worker = .mock),
    (name = "internet", network = (allow = ["public"], tlsOptions = (trustBrowserCas = true))),
  ],
  sockets = [ (name = "http", address = "127.0.0.1:{port}", http = (), service = "main") ],
);
const px1 :Workerd.Worker = (
  modules = [ (name = "index.js", esModule = embed "{rel(worker)}") ],
  compatibilityDate = "2026-12-01",
  globalOutbound = "{outbound}",
  bindings = [
    (name = "PX1_KEY", text = "px1-local-test-key-0123456789abcdef"),
    (name = "AUTH_FLOW", text = "wispcraft"),
    (name = "ALLOW_ORIGINS", text = ""),
  ],
);
const mock :Workerd.Worker = (
  modules = [ (name = "mock.js", esModule = embed "{rel(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mock-upstream.js'))}") ],
  compatibilityDate = "2026-12-01",
);
'''
open(out, 'w', encoding='utf-8').write(cfg)
print('wrote', out)
