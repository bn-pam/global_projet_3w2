{% macro generate_schema_name(custom_schema_name, node) -%}

    {%- set default_schema = target.schema -%}
    {%- if custom_schema_name is none -%}

        {{ default_schema }}

    {%- else -%}

        {{ custom_schema_name | trim }}

    {%- endif -%}

{%- endmacro %}


----"S'il y a un schema_personnalisé défini dans dbt_project.yml (comme ton +schema: STAGING),
----alors utilise uniquement ce nom.
----Sinon (et seulement sinon), utilise le schema_par_défaut."