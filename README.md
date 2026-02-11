## DroidUp SDK 内容

-[x] DroidUp Low Level Api : droidup_api
-[ ] DroidUp Low Level Client : droidup_client
-[ ] DroidUp Biped Control Sample
-[ ] DroidUp Torso Control Sample
-[ ] DroidUp chassis Control Sample

## 编译whl文件

```shell
pip install grpcio==1.65.4
pip install grpcio-tools==1.65.4
python tools/wheels.py build
```

## 查看whl内容
```
 python -m zipfile -l droidup_api-1.0.0-py3-none-any.whl > whl_files.txt
```