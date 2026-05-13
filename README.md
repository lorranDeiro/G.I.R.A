# Projeto: G.I.R.A - Sistema de Gestão de Transportes Aéreos (SGD)

## Descrição do Projeto
O G.I.R.A (Gestão Integrada de Reservas e Aviação) é um sistema backend desenvolvido para gerenciar operações complexas de companhias aéreas. O foco principal deste projeto foi o design e implementação de um sistema robusto de gestão de dados (SGD), cobrindo desde a modelagem relacional de entidades (Passageiros, Voos, Tripulantes, Pagamentos) até a exposição de funcionalidades via uma API RESTful.

### Principais Funcionalidades e Arquitetura:
- **Modelagem de Dados Avançada:** Design de esquema relacional complexo representado em JSON, incluindo normalização e integridade referencial para entidades como Aeroportos, Aeronaves e Escalas.
- **API REST com Flask:** Implementação de endpoints para cadastro de usuários, gestão de voos, registro de aeroportos e geração de relatórios de tráfego.
- **Segurança e Autenticação:** Sistema de login com hash de senhas (Werkzeug) e controle de acesso baseado em tokens **JWT (JSON Web Tokens)** para diferenciar permissões entre Admins e Passageiros.
- **Integração com Banco de Dados:** Persistência de dados utilizando **PostgreSQL** (via Psycopg2), com foco em consultas otimizadas para relatórios estatísticos (ex: Top Destinos nos últimos 12 meses).
- **Gestão de Processos:** Fluxo completo de reserva, desde a disponibilidade de assentos até o processamento de bilhetes e status de voo em tempo real.

## Competências (Skills)
- **Backend Development:** Python, Flask, REST APIs.
- **Gestão de Dados:** SQL, PostgreSQL, Modelagem Relacional (ERD), JSON Schema.
- **Segurança:** JWT (Authentication/Authorization), Password Hashing.
- **Ferramentas e Bibliotecas:** Psycopg2, Werkzeug, PyJWT.
- **Engenharia de Software:** Design de Sistemas, Normalização de Dados, Arquitetura de Software.

