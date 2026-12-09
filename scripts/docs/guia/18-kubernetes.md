# Kubernetes
> Arquitetura do cluster, objetos principais, manifestos YAML, kubectl, rede, armazenamento, configuração, escala automática, segurança, Helm, Kustomize, GitOps e diagnóstico de problemas.

## O que é Kubernetes

Kubernetes (abreviado K8s, porque há oito letras entre o K e o s) é uma plataforma de código aberto para orquestrar contêineres em um cluster de máquinas. Foi criado pelo Google, inspirado no sistema interno Borg, e doado em 2015 à CNCF, da qual foi o primeiro projeto. O Kubernetes automatiza a implantação, a escala, a recuperação de falhas, a descoberta de serviços, o balanceamento de carga, as atualizações progressivas e a configuração de aplicações em contêineres.

O Kubernetes é declarativo: você descreve o estado desejado em manifestos (por exemplo, "quero três réplicas desta imagem") e os controladores trabalham continuamente para que o estado real convirja para o desejado, num ciclo de reconciliação. Se um contêiner cai, ele é recriado; se um nó falha, os pods são reagendados em outros nós. O projeto lança três versões menores por ano, cada uma suportada por cerca de 14 meses.

## Arquitetura do cluster

Um cluster tem um plano de controle (control plane), que toma as decisões, e nós de trabalho (worker nodes), que executam as cargas.

### Componentes do plano de controle

- **kube-apiserver:** a porta de entrada do cluster; expõe a API do Kubernetes, autentica, autoriza, valida e grava os objetos. Todos os componentes e o `kubectl` falam com ele.
- **etcd:** banco chave-valor distribuído e consistente (algoritmo Raft) que guarda todo o estado do cluster. Fazer backup do etcd é essencial em clusters autogerenciados.
- **kube-scheduler:** escolhe em qual nó cada pod novo vai rodar, considerando recursos solicitados, afinidades, taints e tolerations e restrições de topologia.
- **kube-controller-manager:** executa os controladores (de Deployments, ReplicaSets, nós, Jobs, endpoints, contas de serviço) que reconciliam o estado.
- **cloud-controller-manager:** integra com o provedor de nuvem (balanceadores de carga, discos, rotas).

### Componentes dos nós

- **kubelet:** agente em cada nó que garante que os contêineres dos pods atribuídos estejam rodando e saudáveis, e informa o estado ao apiserver.
- **kube-proxy:** mantém as regras de rede (iptables, IPVS ou nftables) que implementam os Services; alguns plugins de rede, como o Cilium com eBPF, o substituem.
- **Runtime de contêineres:** executa os contêineres por meio da CRI (Container Runtime Interface), normalmente containerd ou CRI-O. O suporte direto ao Docker Engine (dockershim) foi removido na versão 1.24, mas imagens criadas com Docker continuam funcionando, porque seguem o padrão OCI.
- **Plugin de rede (CNI):** dá IP aos pods e conecta a rede do cluster (Calico, Cilium, Flannel, Amazon VPC CNI, Azure CNI).

## Objetos fundamentais

### Pod

O Pod é a menor unidade implantável do Kubernetes: um ou mais contêineres que compartilham rede (mesmo IP e portas, falam entre si por `localhost`) e volumes, e são sempre agendados juntos no mesmo nó. Normalmente um pod tem um contêiner principal, às vezes com contêineres auxiliares (sidecars, como proxies e coletores de logs) e init containers (rodam até o fim antes do principal, para preparar algo). Pods são efêmeros: não são recriados por si só e recebem um IP novo quando recriados. Por isso quase nunca se cria pods diretamente; usa-se um controlador como o Deployment.

### Controladores de carga de trabalho

| Objeto | Função | Uso típico |
|---|---|---|
| Deployment | Mantém N réplicas idênticas de um pod e faz atualizações progressivas e rollback, por meio de ReplicaSets | APIs e aplicações web sem estado |
| ReplicaSet | Garante um número de réplicas (gerenciado pelo Deployment) | Raramente usado diretamente |
| StatefulSet | Pods com identidade estável (nomes ordenados `banco-0`, `banco-1`), armazenamento persistente próprio e ordem de criação | Bancos de dados, Kafka, ZooKeeper, Elasticsearch |
| DaemonSet | Um pod em cada nó (ou em nós selecionados) | Coletores de logs e métricas, plugins de rede e armazenamento |
| Job | Executa pods até concluir com sucesso um número de vezes | Migrações, processamento em lote |
| CronJob | Cria Jobs em horários definidos (sintaxe cron) | Rotinas agendadas, backups, relatórios |

### Service

Um Service dá um endereço estável (IP virtual e nome DNS) a um conjunto de pods, selecionados por labels, e balanceia o tráfego entre eles. O DNS interno resolve `nome-do-servico.namespace.svc.cluster.local`, e dentro do mesmo namespace basta o nome do serviço.

| Tipo de Service | Acesso |
|---|---|
| ClusterIP | Padrão: acessível só dentro do cluster |
| NodePort | Expõe uma porta (30000 a 32767) em todos os nós |
| LoadBalancer | Cria um balanceador de carga externo no provedor de nuvem |
| ExternalName | Alias DNS para um nome externo |
| Headless (`clusterIP: None`) | Sem IP virtual; o DNS retorna o IP de cada pod (usado com StatefulSets) |

### Ingress e Gateway API

O Ingress define regras de roteamento HTTP e HTTPS de fora para dentro do cluster (por host e caminho, com terminação TLS), executadas por um Ingress Controller instalado no cluster (Traefik, HAProxy, Contour, Kong, AWS Load Balancer Controller, NGINX da F5, entre outros). O controlador comunitário ingress-nginx, um dos mais usados, foi aposentado pelo projeto Kubernetes em março de 2026, sem novas versões nem correções de segurança depois disso; quem o usava deve migrar para outro controlador ou para a Gateway API. A API Ingress em si continua estável.

A Gateway API é a evolução oficial do Ingress, com recursos separados por papel: GatewayClass (tipo de implementação, do provedor), Gateway (o ponto de entrada, do operador do cluster) e rotas (HTTPRoute, GRPCRoute, TLSRoute, dos times das aplicações), com suporte nativo a divisão de tráfego por peso, cabeçalhos e espelhamento.

### Namespaces, labels e anotações

Namespaces dividem o cluster logicamente (por equipe, ambiente ou aplicação), com cotas de recursos (ResourceQuota, LimitRange), permissões e políticas de rede próprias. Namespaces padrão: `default`, `kube-system` (componentes do sistema), `kube-public` e `kube-node-lease`. Labels são pares chave-valor usados para selecionar e agrupar objetos (`app: api`, `ambiente: prod`); seletores de labels ligam Services e Deployments aos pods. Anotações guardam metadados não usados em seleção (configurações de ferramentas, descrição, URLs).

## Manifesto de exemplo

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: loja
  labels:
    app: api
spec:
  replicas: 3
  revisionHistoryLimit: 5
  selector:
    matchLabels:
      app: api
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  template:
    metadata:
      labels:
        app: api
    spec:
      serviceAccountName: api
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: ghcr.io/empresa/loja-api:1.4.2
          ports:
            - containerPort: 3000
          envFrom:
            - configMapRef:
                name: api-config
          env:
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: api-secretos
                  key: database-url
          resources:
            requests:
              cpu: 250m
              memory: 256Mi
            limits:
              memory: 512Mi
          readinessProbe:
            httpGet:
              path: /pronto
              port: 3000
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /saude
              port: 3000
            initialDelaySeconds: 10
            periodSeconds: 10
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
---
apiVersion: v1
kind: Service
metadata:
  name: api
  namespace: loja
spec:
  selector:
    app: api
  ports:
    - port: 80
      targetPort: 3000
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api
  namespace: loja
spec:
  ingressClassName: traefik
  tls:
    - hosts: [api.loja.exemplo.com]
      secretName: api-tls
  rules:
    - host: api.loja.exemplo.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: api
                port:
                  number: 80
```

Todo manifesto tem `apiVersion`, `kind`, `metadata` (nome, namespace, labels) e `spec` (o estado desejado); o Kubernetes acrescenta `status` (o estado observado). Vários objetos podem ficar no mesmo arquivo separados por `---`.

## Configuração e segredos

- **ConfigMap:** guarda configurações não sensíveis (variáveis, arquivos de configuração), injetadas como variáveis de ambiente ou montadas como arquivos.
- **Secret:** guarda dados sensíveis (senhas, tokens, certificados TLS). Por padrão, Secrets são apenas codificados em Base64, não criptografados: habilite a criptografia em repouso no etcd, restrinja o acesso por RBAC e, de preferência, sincronize segredos de um cofre externo com o External Secrets Operator, o Secrets Store CSI Driver ou o Sealed Secrets (segredos criptografados que podem ir para o Git).
- Variáveis de ambiente lidas de ConfigMaps e Secrets não são atualizadas em pods já em execução; arquivos montados são atualizados após algum tempo. Para aplicar mudanças, reinicie o Deployment (`kubectl rollout restart`).

## Armazenamento

- **Volume:** diretório acessível aos contêineres do pod; tipos efêmeros como `emptyDir` vivem enquanto o pod existir.
- **PersistentVolume (PV):** um pedaço de armazenamento do cluster (disco de nuvem, NFS), com ciclo de vida independente dos pods.
- **PersistentVolumeClaim (PVC):** o pedido de armazenamento feito pela aplicação (tamanho e modo de acesso); o Kubernetes o vincula a um PV.
- **StorageClass:** define o tipo de armazenamento e permite provisionamento dinâmico: ao criar o PVC, o disco é criado automaticamente pelo driver CSI (Container Storage Interface), como o EBS CSI na AWS.
- **Modos de acesso:** ReadWriteOnce (um nó lê e grava), ReadOnlyMany (vários nós leem), ReadWriteMany (vários nós leem e gravam, exige NFS, EFS, Azure Files e similares) e ReadWriteOncePod.
- **Política de retenção:** `Delete` apaga o disco junto com o PVC; `Retain` preserva.

## Saúde, recursos e escala

### Probes

| Probe | Pergunta | Se falhar |
|---|---|---|
| Liveness | O contêiner está vivo ou travado? | O kubelet reinicia o contêiner |
| Readiness | O contêiner está pronto para receber tráfego? | O pod é retirado dos endpoints do Service, sem reiniciar |
| Startup | A aplicação já terminou de iniciar? | Enquanto não passa, as outras probes esperam; útil para aplicações lentas para iniciar |

As probes podem ser HTTP (`httpGet`), TCP (`tcpSocket`), gRPC ou comando (`exec`). A liveness não deve depender de serviços externos (como o banco), senão uma falha no banco reinicia todos os pods em cascata; a readiness pode verificar dependências essenciais.

### Requests, limits e classes de QoS

`requests` é a quantidade de CPU e memória reservada para o contêiner, usada pelo agendador para escolher o nó. `limits` é o máximo que ele pode usar. CPU é medida em núcleos ou milicores (`250m` é um quarto de núcleo) e, se o limite é atingido, o contêiner é estrangulado (throttling). Memória é medida em bytes (`256Mi`) e, se o limite é ultrapassado, o contêiner é encerrado com OOMKilled. Classes de qualidade de serviço: Guaranteed (requests iguais aos limits em todos os contêineres), Burstable (algum request definido) e BestEffort (nada definido, primeiro a ser despejado sob pressão de memória). Uma prática comum é definir requests de CPU e memória e limite apenas de memória.

### Escala automática

- **HPA (Horizontal Pod Autoscaler):** ajusta o número de réplicas conforme métricas (uso de CPU ou memória pelo metrics-server, ou métricas personalizadas e externas, como tamanho de fila).
- **VPA (Vertical Pod Autoscaler):** recomenda ou ajusta requests e limits.
- **Cluster Autoscaler e Karpenter:** adicionam e removem nós conforme há pods pendentes ou nós ociosos.
- **KEDA:** escala por eventos (mensagens em filas, Kafka, métricas do Prometheus), inclusive até zero réplicas.
- **PodDisruptionBudget (PDB):** garante um número mínimo de pods disponíveis durante interrupções voluntárias (manutenção de nós, atualizações).

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api
  namespace: loja
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 3
  maxReplicas: 20
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 60
```

### Agendamento

O agendador considera `nodeSelector` (rodar em nós com certos labels), afinidade e antiafinidade de nós e de pods (por exemplo, espalhar réplicas em zonas diferentes), taints e tolerations (nós que repelem pods, exceto os que toleram, como nós com GPU), `topologySpreadConstraints` (distribuição equilibrada entre zonas e nós) e prioridades com preempção.

## Atualizações e rollback

O Deployment faz rolling update por padrão: cria pods da nova versão e remove os antigos aos poucos, respeitando `maxSurge` (quantos pods extras podem existir) e `maxUnavailable` (quantos podem ficar indisponíveis), e só avança quando os novos pods ficam prontos (readiness). Cada mudança no template gera uma nova revisão, e é possível voltar com `kubectl rollout undo`. Estratégias como blue/green e canary são feitas com duas versões e roteamento (Gateway API, service mesh) ou com ferramentas como Argo Rollouts e Flagger.

## Segurança no Kubernetes

- **Autenticação e RBAC:** usuários e grupos (normalmente via OIDC ou IAM do provedor) e ServiceAccounts (identidades dos pods). Role e ClusterRole definem permissões (verbos sobre recursos); RoleBinding e ClusterRoleBinding as atribuem. Aplique o menor privilégio e não use o ServiceAccount padrão com permissões amplas.
- **Pod Security Standards:** três perfis (Privileged, Baseline, Restricted) aplicados por namespace com o Pod Security Admission (que substituiu as PodSecurityPolicies, removidas na versão 1.25).
- **securityContext:** executar como não root, sem escalonamento de privilégio, sistema de arquivos somente leitura, capacidades removidas e perfil seccomp.
- **NetworkPolicy:** firewall entre pods; por padrão todo pod fala com todo pod, então crie uma política de negação padrão e libere só o necessário (exige plugin de rede compatível, como Calico ou Cilium).
- **Políticas de admissão:** Kyverno, OPA Gatekeeper e ValidatingAdmissionPolicy (nativa, com CEL) impõem regras (proibir `latest`, exigir limits, exigir imagens assinadas).
- **Imagens:** registros confiáveis, varredura de vulnerabilidades, assinatura e verificação.
- **Segredos:** criptografia do etcd, cofre externo, RBAC restrito.
- **Auditoria e detecção em tempo de execução:** logs de auditoria da API e ferramentas como Falco.
- **Identidade de carga de trabalho na nuvem:** IRSA ou EKS Pod Identity na AWS, Workload Identity no Azure e no Google Cloud, para os pods acessarem serviços de nuvem sem chaves fixas.

## kubectl: comandos essenciais

| Comando | O que faz |
|---|---|
| `kubectl get pods -n loja -o wide` | Lista pods com nó e IP |
| `kubectl get all -n loja` | Lista os principais objetos do namespace |
| `kubectl describe pod api-7d9c -n loja` | Detalhes e eventos do pod (primeiro passo para diagnosticar) |
| `kubectl logs -f deploy/api -n loja` | Acompanha os logs |
| `kubectl logs api-7d9c --previous` | Logs da execução anterior (após reinício) |
| `kubectl exec -it api-7d9c -- sh` | Terminal dentro do contêiner |
| `kubectl apply -f k8s/` | Cria ou atualiza objetos a partir de manifestos (declarativo) |
| `kubectl delete -f k8s/api.yaml` | Remove os objetos do manifesto |
| `kubectl diff -f k8s/` | Mostra o que mudaria antes de aplicar |
| `kubectl rollout status deploy/api` | Acompanha uma atualização |
| `kubectl rollout undo deploy/api` | Volta para a revisão anterior |
| `kubectl rollout restart deploy/api` | Reinicia os pods de forma progressiva |
| `kubectl scale deploy/api --replicas=5` | Altera o número de réplicas |
| `kubectl set image deploy/api api=ghcr.io/empresa/loja-api:1.4.3` | Troca a imagem |
| `kubectl port-forward svc/api 8080:80` | Encaminha uma porta local para o serviço |
| `kubectl get events --sort-by=.lastTimestamp` | Eventos recentes do cluster |
| `kubectl top pods` / `kubectl top nodes` | Uso de CPU e memória (exige metrics-server) |
| `kubectl config get-contexts` / `use-context` | Lista e troca de cluster |
| `kubectl create secret generic api-secretos --from-literal=chave=valor` | Cria um Secret |
| `kubectl explain deployment.spec.strategy` | Documentação dos campos |
| `kubectl auth can-i delete pods -n loja` | Verifica permissões |
| `kubectl drain no-1 --ignore-daemonsets` | Esvazia um nó para manutenção |

Ferramentas complementares: k9s (interface de terminal), Lens e Headlamp (interfaces gráficas), kubectx e kubens (trocar contexto e namespace), stern (logs de vários pods).

## Empacotamento e implantação

### Helm

Helm é o gerenciador de pacotes do Kubernetes. Um chart é um pacote com templates de manifestos (sintaxe de templates Go), um arquivo `values.yaml` com valores padrão e metadados em `Chart.yaml`. Cada instalação de um chart é uma release, com histórico de revisões. Comandos: `helm repo add`, `helm search repo`, `helm install loja ./chart -f values-prod.yaml`, `helm upgrade --install`, `helm rollback loja 3`, `helm list`, `helm template` (renderiza sem instalar), `helm uninstall`. Charts são distribuídos em repositórios ou como artefatos OCI em registros de contêiner.

### Kustomize

Kustomize personaliza manifestos YAML sem templates, usando uma base comum e sobreposições (overlays) por ambiente que aplicam patches, trocam imagens, adicionam labels e geram ConfigMaps e Secrets. É integrado ao kubectl (`kubectl apply -k overlays/prod`).

### GitOps

GitOps é a prática de usar um repositório Git como fonte da verdade do estado desejado do cluster: um agente dentro do cluster (Argo CD ou Flux) compara continuamente o Git com o cluster e aplica as diferenças. Implantações e rollbacks viram pull requests e reverts, com auditoria e revisão, e alterações manuais no cluster são detectadas e corrigidas.

### Operators e CRDs

Custom Resource Definitions (CRDs) acrescentam novos tipos de objetos à API do Kubernetes (por exemplo, `PostgresCluster` ou `Certificate`). Um Operator é um controlador personalizado que gerencia aplicações complexas usando esses recursos, codificando o conhecimento operacional (instalação, backup, failover, atualização). Exemplos: cert-manager (certificados TLS com Let's Encrypt), CloudNativePG e Zalando Postgres Operator, Strimzi (Kafka), Prometheus Operator.

## Onde rodar Kubernetes

- **Gerenciado na nuvem:** Amazon EKS, Azure AKS, Google GKE (com o modo Autopilot), DigitalOcean Kubernetes, Oracle OKE. O provedor opera o plano de controle.
- **Distribuições corporativas:** Red Hat OpenShift, Rancher (RKE2), VMware Tanzu.
- **Leves e de borda:** k3s, MicroK8s, k0s.
- **Desenvolvimento local:** kind (Kubernetes em contêineres Docker), minikube, k3d, Docker Desktop e Rancher Desktop.
- **Instalação manual:** kubeadm.

## Diagnóstico de problemas comuns

| Sintoma | Causa provável | O que verificar |
|---|---|---|
| `Pending` | Nenhum nó tem recursos, afinidade ou toleration compatível, ou PVC sem volume | `kubectl describe pod` (eventos do scheduler), capacidade dos nós |
| `ImagePullBackOff` / `ErrImagePull` | Nome ou tag errados, imagem privada sem credencial, registro inacessível | Nome da imagem, `imagePullSecrets`, permissões do nó no registro |
| `CrashLoopBackOff` | O contêiner inicia e termina repetidamente: erro na aplicação, configuração ou variável ausente, liveness agressiva | `kubectl logs --previous`, variáveis e secrets, probes |
| `OOMKilled` | O contêiner passou do limite de memória | Aumentar o limite, investigar vazamento, ajustar heap (JVM, Node.js) |
| `CreateContainerConfigError` | ConfigMap ou Secret referenciado não existe | Nomes e chaves referenciados |
| Pod `Running` mas sem tráfego | Readiness falhando ou seletor do Service não corresponde aos labels | `kubectl get endpoints`, labels, probes |
| `Evicted` | Pressão de disco ou memória no nó | Recursos do nó, requests e limits |
| Serviço inacessível de outro pod | NetworkPolicy, DNS, porta errada | `kubectl exec` com `nslookup` e `curl`, políticas de rede |

## Perguntas frequentes sobre Kubernetes

### O que é um Pod?

É a menor unidade de execução do Kubernetes: um ou mais contêineres que compartilham o mesmo IP, portas e volumes e são agendados juntos no mesmo nó. Pods são descartáveis e normalmente gerenciados por um Deployment, StatefulSet ou outro controlador.

### Qual a diferença entre Deployment e StatefulSet?

O Deployment gerencia pods idênticos e intercambiáveis, sem identidade fixa, ideal para aplicações sem estado. O StatefulSet dá a cada pod um nome estável e ordenado, um volume persistente próprio e criação e remoção em ordem, ideal para bancos de dados e sistemas distribuídos com estado.

### Qual a diferença entre Service e Ingress?

O Service dá um endereço estável e balanceia o tráfego para um conjunto de pods, principalmente dentro do cluster (ou expõe uma porta ou um balanceador). O Ingress (e a Gateway API) define regras HTTP e HTTPS de entrada, como roteamento por domínio e caminho e terminação TLS, encaminhando para Services.

### Qual a diferença entre liveness e readiness probe?

A liveness verifica se o contêiner está vivo; se falhar, o contêiner é reiniciado. A readiness verifica se está pronto para receber tráfego; se falhar, o pod sai do balanceamento do Service, mas não é reiniciado.

### O que é CrashLoopBackOff?

É o estado em que o contêiner inicia, falha e é reiniciado repetidamente, com intervalos de espera cada vez maiores entre as tentativas. Para diagnosticar, veja os logs da execução anterior com `kubectl logs --previous` e os eventos com `kubectl describe pod`.

### Secrets do Kubernetes são seguros?

Por padrão, os Secrets são apenas codificados em Base64 e guardados no etcd. Para torná-los seguros, habilite a criptografia em repouso do etcd, restrinja o acesso por RBAC, evite expor segredos em logs e prefira integrar um cofre externo (AWS Secrets Manager, Azure Key Vault, HashiCorp Vault) com o External Secrets Operator.

### O que é Helm?

É o gerenciador de pacotes do Kubernetes. Ele empacota manifestos em charts parametrizados por valores, instala e atualiza aplicações como releases versionadas e permite voltar a versões anteriores com `helm rollback`.

### Preciso de Kubernetes?

Nem sempre. Kubernetes compensa quando há muitos serviços, necessidade de alta disponibilidade, escala automática e uma equipe para operar a plataforma (ou um serviço gerenciado). Para poucas aplicações, alternativas mais simples como Docker Compose em um servidor, Amazon ECS com Fargate, Google Cloud Run, Azure Container Apps ou uma PaaS reduzem o trabalho operacional.
