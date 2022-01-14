# This is a checklist for things to do for dockerisation of 'Chakra'

- [ ] Move constants into ENV for backend as well as Transpiler (if any)
- [ ] Swap subprocess creation for http request in Backend generator/utils/transpiler.py
- [ ] Create a flask server which takes the request and passes it onto the transpiler. (Multithreaded goes brrr)
- [ ] Deal with file creation inside a fixed /media folder in chakra filemanager
- [ ] Write dockerfiles for backend and frontend
- [ ] Configure nginx and these dockerfiles to have a dev as well as prod mode (omniport inspired)
- [ ] Publish images on docker hub
- [ ] Dockerisation done! ./enjoy
