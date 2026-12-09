# k8s

Non applicable : le pipeline a été exécuté en local (Spark en mode `local[*]`, sans cluster
Kubernetes), le service Onyxia n'ayant pas pu être utilisé. Aucun manifeste n'a donc été écrit.

En mode Onyxia, le pipeline tourne dans un service « jupyter-pyspark », c'est-à-dire un pod
Kubernetes déployé par Onyxia dans le namespace de l'utilisateur ; sa configuration peut être
exportée ici avec :

```bash
kubectl get pod <pod-du-service> -o yaml > k8s/onyxia_service_pod.yaml
```
