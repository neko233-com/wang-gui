## 1. Rendering
- [x] 1.1 Measure the original dense panel and capture the GPU frame.
- [x] 1.2 Implement Wang-only bounded native batches with ordering barriers.
- [x] 1.3 Verify fall-through, clipping, labels, mesh, capture and presentation on GPU.
- [x] 1.4 Re-run the Editor consumer, Wang tests and OpenSpec.

## Windows x64 evidence
- See build/batch-final.json. All eighteen final GPU captures SHA-256 CA8047FFB191EA8D4D7DAD5051EC1F41E51992C632901DFF64CCE7DBC00F6A13.
- Unchanged hello (3F339B6696E57919973FFA14D28B59E10DDD7E5B3E1D80847FD4006E6697C469) and mesh (9A136D582978739CDF41E6A51EC920E85C6E6167826E28ADA459C6D0D24B1B6D) readbacks; interpreter and native suites 3/3 each.
- BlackEngine-Editor: verify.ps1 -Tools -Models, verify-gameplay.ps1 -Sprites -Live and verify-gameplay.ps1 -Live passed; logs in ../BlackEngine/build/scope-ui-final-{1,2,3}.log. Both games committed v1 then v2.
