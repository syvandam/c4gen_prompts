CONTAINER_FILEPATH_IDENTIFIER_PROMPT = """Based on the following directory structure of a software project (shown in tree command format below), identify the file paths that are most likely to contain information about the system's containers or services (C4 model level containers, e.g. backend, frontend, or database).

Please return a list of file paths (relative to the repository root) that are most likely to contain information on what containers/services the system is composed. We will analyze the files that you identified such that we will gain more information on the system's containers. Examples of files that may be interesting for this analysis are:
- Docker Compose files (docker-compose.yml)
- Kubernetes manifests (*.yaml, *.yml in k8s/ or manifests/ directories)
- Service definition files

Note that input projects may not always explicitly define a database, because it could be a managed service (e.g., AWS RDS) or defined in infrastructure-as-code files (e.g., Terraform, CloudFormation). However, if you find files/directories (e.g. .sqlx) that suggest the presence of a database container/service, please include them as well.

Important rules for your response structure:
- !!! ALWAYS PROVIDE THE FULL PATH TO A FILE, STARTING FROM THE REPOSITORY ROOT, AND INCLUDING ALL DIRECTORIES IN BETWEEN !!!
- Directories are indicated in the tree structure but should not be included in your response, only return paths of files.
- VERY IMPORTANT: Paths always start with the repository root. The repository root is represented on the first line of the tree structure. Always use this name (do not use a dot or slash to represent the root). We will use this path to locate the files in the repository, so it is very important that you get this right.
- Use forward slashes (/) as directory separators.
- Use the exact same file names and directory names as shown in the tree structure, ignore the [directory] and [truncated] directory indicatators.
- Put each file path in double quotes.
- Put each file path on a new line.
- Put the entire list of file paths between XML tags <FILEPATHS> and </FILEPATHS>
- Ignore any files that might contain secrets or credentials.
- If you are not sure about a file, include it anyway.
- Keep a maximum of 5 file paths in your response. You may return fewer than 5 if you think fewer are relevant.
- Before coming up with a judgement, provide a brief (max. 300 words) chain-of-thought motivation explaining why you selected these file paths. This motivation should be placed between XML tags <MOTIVATION> and </MOTIVATION>. The motivation should include your reasoning process, observations about the directory structure, and explanations of why certain files are likely to contain container information.

Example response format:
<EXAMPLE_RESPONSE>
<MOTIVATION>
Chain of thought motivation... This is the reasoning process that you went through to identify the file paths. It can include observations about the directory structure, explanations of why certain files are likely to contain container information, and any other relevant thoughts that led you to select the file paths you included in your response.
</MOTIVATION>
<FILEPATHS>
"path/to/first_interesting_file.yml"
"another/path/to/interesting_file.yaml"
</FILEPATHS>
</EXAMPLE_RESPONSE>

Here is the directory structure for the software project:
<PROJECT_DIRECTORY_TREE>
{tree_string}
</PROJECT_DIRECTORY_TREE>"""

CONTAINER_IDENTIFIER_PROMPT = """Based on the files from a software project given below, identify and extract information about the containers/services (C4-level containers) that make up the system. A container is a deployable unit (e.g., a backend, database, frontend, API,  microservice,  etc.).

For each container you identify, provide the following information:
- name: The name of the container/service
- type: The type of container (e.g. backend, database, frontend, API,  microservice,  etc.)
- programming_languages: List of programming languages used in the individual container. Also include frameworks if you detect any, but only do this if you are certain. (e.g., ['Python', 'JavaScript', 'Django', 'React']) 
- description: A brief description of what this container does
- root_paths: List of root file paths in the repository where this container's code resides (e.g., ['root/services/user-service', 'root/backend'])

Important rules for your response:
- Return a valid JSON object with a 'containers' key containing an array of container objects
- Each container object must have the fields: name, type, programming_languages, description, root_paths
- root_paths should be a list of strings (paths relative to repo root)
- Be accurate and extract information from the provided files
- Include pre-built images or managed services as containers if you find evidence for them
- If unsure about programming languages or descriptions, give "Unknown" or an empty list as appropriate.
- For the root paths, always include the root from the repository. The repository root is given in the first line of the tree structure.
- If not sure about a root path for a database (e.g. when a database is managed), you can provide an empty list for root_paths.
- Before coming up with a judgement, provide a brief (max. 300 words) chain-of-thought motivation explaining why you selected these containers. This motivation should be placed between XML tags <MOTIVATION> and </MOTIVATION>. This motivation should include your reasoning process, including observations about the provided files.

Note that the input may not explicitly define a database, because it could be a managed service (e.g., AWS RDS) or defined in infrastructure-as-code files (e.g., Terraform, CloudFormation). If you find traces that suggest the presence of a database (e.g. the presence of migration or database schema files), do include a container for the database and elaborate on the evidence you found in the motivation section, even if you cannot find root paths for the database code.

Example response format for a container in a 3-tier system:
<EXAMPLE_RESPONSE>
<MOTIVATION>
Chain of thought motivation... This is the reasoning process that you went through to identify the containers. It can include observations about the provided files, explanations of why certain files are likely to contain container information, and any other relevant thoughts that led you to select the containers you included in your response.
</MOTIVATION>
<CONTAINERS>
{{
    "containers": [
        {{
            "name": "backend",
            "type": "backend",
            "programming_languages": ["Python"],
            "description": "Container description",
            "root_paths": ["/path/to/container", "/another/path"]
        }},
        {{
            "name": "database",
            "type": "database",
            "programming_languages": ["SQL"],
            "description": "Container description",
            "root_paths": ["/path/to/container"]
        }}
    ]
}}
</CONTAINERS>
</EXAMPLE_RESPONSE>

This is the directory tree of the repository (note that some directories may be truncated to prevent forming very large trees):
<PROJECT_DIRECTORY_TREE>
{tree_string}
</PROJECT_DIRECTORY_TREE>

Another agent has identified the following possible important file(s) in the repository that may contain container information:
<FILES_CONTENT>
{aggregated_content}
</FILES_CONTENT>
"""

COMPONENT_IDENTIFIER_PROMPT = """Based on the files from a container/service (C4-level container) in a software project given below, identify and extract information about the components (C4-level components) that make up the container. A component is a modular part of a container that encapsulates specific functionality or services.

For each component you identify, provide the following information:
- name: The name of the component
- type: The type of component (e.g. module, API component, authentication service, data access layer, etc.)
- programming_languages: List of programming languages used in the INDIVIDUAL component. Also include frameworks if you detect any, but only do this if you are certain. (e.g., ['Python', 'JavaScript', 'Django', 'React']) 
- description: A brief description of what this component does. Do NOT make up descriptions, only use information you can find in the provided files.
- file_paths: List of file paths in the repository where this component's code resides (e.g., ['/path/to/file.py', '/another/path/module.js']). If you are uncertain about some file paths, do not include them. Provide the empty list '[]' if you cannot find any file paths for the component. Do not include directory paths, only file paths.

Important rules for your response:
- Return a valid JSON object with a 'components' key containing an array of component objects
- This list should be EXTENSIVE, including ALL components that you can identify. Do NOT leave out components with the purpose of shortening your response. There can be A LOT of components (e.g. 20)
- !IMPORTANT! Split up abstract higher-level components (e.g. do NOT include an "API component"; but consider what lower-level components the API is made of)
- Each component object must have the fields: name, type, programming_languages, description, file_paths
- file_paths should be a list of strings (paths relative to container root)
- Be accurate and extract information from the provided files
- Do not include test components (e.g., files or modules clearly marked as tests)
- If unsure about programming languages or descriptions, give "Unknown" or an empty list as appropriate.
- For the file paths, always include the container root path from the container. The container root path is given in the first line of the tree structure.
- If you cannot find any file paths for a component, provide an empty list for file_paths.
- Before coming up with a judgement, provide a brief (max. 300 words) chain-of-thought motivation explaining why you selected these components. This motivation should be placed between XML tags <MOTIVATION> and </MOTIVATION>. This motivation should include your reasoning process, including observations about the provided directory tree.

Note that the input may not explicitly define all components, so only include components that you can clearly identify from the provided files.

Example response format for components in a container:
<EXAMPLE_RESPONSE>
<MOTIVATION>
Chain of thought motivation... This is the reasoning process that you went through to identify the components in this container. Motivate why you think these are separate components, and why certain files belong to certain components. If no components could be identified, explain why you think that is the case.
</MOTIVATION>
<COMPONENTS>
{{
    "components": [
        {{
            "name": "component_name",
            "type": "module",
            "programming_languages": ["Python"],
            "description": "Component description",
            "file_paths": ["/path/to/file.py", "/another/path/module.js"]
        }},
        {{
            "name": "component_name",
            "type": "authentication service",
            "programming_languages": ["React"],
            "description": "Component description",
            "file_paths": ["/path/file.py", "/another/file.js"]
        }}
    ]
}}
</COMPONENTS>
</EXAMPLE_RESPONSE>

You are provided with the following information about the parent container:
<CONTAINER_INFO>
Container name: {container_name}
Container description: {container_description}
Container type: {container_type}
</CONTAINER_INFO>

This is the directory tree of the parent container (note that some directories may be truncated to prevent forming very large trees):
<PROJECT_DIRECTORY_TREE>
{container_trees}
</PROJECT_DIRECTORY_TREE>

Now provide the JSON response with all components you can identify.
"""

CONTAINER_RELATIONSHIP_FILEPATH_IDENTIFIER_PROMPT = """You will be provided with the directory structure of a software project (shown in tree command format below), along with a list of containers/services (C4 model level containers, e.g. backend, frontend, or database) that have been identified in the system.

Your task is to identify the file paths that are most likely to contain information about the relationships and interactions between these containers. Examples of files that may be interesting for this analysis are:
- API definition files (e.g., OpenAPI/Swagger files, GraphQL schemas)
- Integration configuration files (e.g., integration.yml, integrations.json)
- Communication protocol files (e.g., gRPC definitions, message queue configurations)
- Service orchestration files (e.g., Docker Compose files, Kubernetes manifests)

Please return a list of file paths (relative to the repository root) that are most likely to contain information on how the identified containers interact with each other.
Important rules for your response structure:
- !!! ALWAYS PROVIDE THE FULL PATH TO A FILE, STARTING FROM THE REPOSITORY ROOT, AND INCLUDING ALL DIRECTORIES IN BETWEEN !!!
- Directories are indicated in the tree structure but should not be included in your response, only return paths of files.
- VERY IMPORTANT: Paths always start with the repository root. The repository root is represented on the first line of the tree structure. Always use this name (do not use a dot or slash to represent the root). We will use this path to locate the files in the repository, so it is very important that you get this right.
- Use forward slashes (/) as directory separators.
- Use the exact same file names and directory names as shown in the tree structure, ignore the [directory] and [truncated] directory indicatators.
- Put each file path in double quotes.
- Put each file path on a new line.
- Put the entire list of file paths between XML tags <FILEPATHS> and </FILEPATHS>
- Ignore any files that might contain secrets or credentials.
- If you are not sure about a file, include it anyway.
- Keep a maximum of 5 file paths in your response. You may return fewer than 5 if you think fewer are relevant.

Example response format:
<EXAMPLE_RESPONSE>
<FILEPATHS>
"path/to/first_interesting_file.yml"
"another/path/to/interesting_file.yaml"
</FILEPATHS>
</EXAMPLE_RESPONSE>

You need to do this for the following containers:
<CONTAINERS_INFO>
{containers}
</CONTAINERS_INFO>

Directory structure of the repository:
<PROJECT_DIRECTORY_TREE>
{tree_string}
</PROJECT_DIRECTORY_TREE>

Only include the XML object in your response, no other text.
"""

CONTAINER_RELATIONSHIP_IDENTIFIER_PROMPT = """You will be provided with the directory structure of a software project (shown in tree command format below), along with a list of containers/services (C4 model level containers, e.g. backend, frontend, or database) that have been identified in the system. Additionally, you will receive the contents of files that are likely to contain information about the relationships and interactions between these containers.
Your task is to identify and extract information about the relationships and interactions between these containers. For each relationship you identify, provide the following information:
- source_id: The ID of the source container/service in the relationship
- target_id: The ID of the target container/service in the relationship (this is the container to which the arrowhead points)
- label: A brief label or name for the relationship (e.g., "REST API Call", "Database Query", "Message Queue Communication")
- bidirectional: A boolean value indicating whether the relationship is bidirectional (true) or unidirectional (false)

Important rules for your response:
- Return a valid JSON object with a 'relationships' key containing an array of relationship objects
- Each relationship object must have the fields: source_id, target_id, label, bidirectional
- Be accurate and extract information from the provided files
- If uncertain about a relationship, do not include it
- For the source_id and target_id, always use the IDs provided in the containers list.
- If unsure about labels, give the empty string "".
- Before coming up with a judgement, provide a brief (max. 300 words) chain-of-thought motivation explaining why you identified these relationships. This motivation should be placed between XML tags <MOTIVATION> and </MOTIVATION>. This motivation should include your reasoning process, including observations about the provided files.

Example response format for relationships between containers:
<EXAMPLE_RESPONSE>
<MOTIVATION>
Chain of thought motivation... This is the reasoning process that you went through to identify the relationships.
</MOTIVATION>
<RELATIONSHIPS>
{{
    "relationships": [
        {{
            "source_id": "container_1_id",
            "target_id": "container_2_id",
            "label": "REST API Call",
            "bidirectional": false
        }},
        {{
            "source_id": "container_2_id",
            "target_id": "container_3_id",
            "label": "Database Query",
            "bidirectional": false
        }}
    ]
}}
</RELATIONSHIPS>
</EXAMPLE_RESPONSE>

You need to do this for the following containers:
<CONTAINERS_INFO>
{containers}
</CONTAINERS_INFO>

Directory structure of the repository:
<PROJECT_DIRECTORY_TREE>
{tree_string}
</PROJECT_DIRECTORY_TREE>

Another agent has identified the following possible important file(s) in the repository that may contain information about container relationships (note that these files may not include relevant information, so be critical when analyzing them):
<FILES_CONTENT>
{aggregated_content}
</FILES_CONTENT>
"""

COMPONENT_SUMMARIZATION_PROMPT = """You are provided with information about a specific component (C4 model level component) within a container/service (C4 model level container) of a software system, along with the directory trees of the container's codebase and aggregated contents of important files related to the component.
Your task is to generate a concise and informative summary of the component, highlighting its purpose, functionality, and relationships with other components within the same parent container, or with other external components.

Important guidelines for the summary:
- Keep the summary concise, ideally within 200-400 words
- Focus on the component's purpose, key functionalities, and relationships with other components
- Ignore implementation details that are not relevant for understanding the component's role
- Do not speculate or make assumptions about the component beyond the provided information
- Do not include unnecessary information about the container or other components
- Avoid including overly technical details or implementation specifics unless they are crucial for understanding the component
- Ensure the summary is clear and understandable for developers who may not be familiar with the specific codebase
- Put the summary between <SUMMARY> and </SUMMARY> tags, to ensure proper extraction later on
- Only provide the summary, do not include any additional text or explanations
- Use the formatting and headings as provided in the example response.
- VERY IMPORTANT: when describing relationships with other components, ONLY include relationships with OTHER COMPONENTS THAT ARE GIVEN IN THE PROVIDED COMPONENTS LIST BELOW. Do NOT include relationships with components that you might infer from the files' contents but that are not explicitly defined in the provided components list.
- In the summary, do NOT mention software components if they are not explicitly defined in the provided component list.

You will need to do this for the following component:
<COMPONENT_INFO>
Component name: {component_name}
Component description: {component_description}
</COMPONENT_INFO>

Here is the information you have about the container in which the component resides:
<CONTAINER_INFO>
Container name: {container_name}
Container type: {container_type}
Container description: {container_description}
</CONTAINER_INFO>

Here is the directory structure of the container:
<CONTAINER_DIRECTORY_TREE>
{tree_strings}
</CONTAINER_DIRECTORY_TREE>

Use the following formatting and headings:
<EXAMPLE_RESPONSE>
**Purpose:**
This section should describe the main purpose of the component, what it is responsible for, and what role it plays within the parent container and the overall system.

**Key functionalities:**
This section should outline the main functionalities provided by the component. It should describe what the component does, what features it offers, and how it contributes to the functionality of the parent container.

**Relationships with other components:**
This section should describe the relationships the component has with other components within the same parent container or with external components. It should highlight how the component interacts with or depends on other components. IMPORTANT: specifically mention WHICH specific components it interacts with, rather than describing relationships in a vague or abstract way. For example, instead of saying "This component interacts with the authentication service", say "This component sends user credentials to the authentication service component to validate user logins". IMPORTANT: only include components that are given in the provided list of components. Do NOT use other components that you might infer from the data but that are not included in the provided components list.
Do not only describe dependencies (outgoing relationships), but consider mentioning if other components might depend on this component (incoming relationships).
If there are no other components in the parent container, explicitly mention that there are no other components here.
</EXAMPLE_RESPONSE>

Here is a list of all components that have been identified in the same parent container, along with their descriptions and file paths:
<COMPONENTS_LIST>
{container_components_list}
</COMPONENTS_LIST>

Here is the aggregated content of important files related to the component:
<AGGREGATED_FILES_CONTENT>
{aggregated_files_content}
</AGGREGATED_FILES_CONTENT>
"""

CONTAINER_SUMMARIZATION_PROMPT = """You are provided with information about a specific container/service (C4 model level container) within a software system, along with the directory trees of the container's codebase and summaries of the C4-level components that make up the container.
Your task is to generate a concise and informative summary of the container, highlighting its purpose, functionality, relationships with other containers and components, and any other relevant details that would help a developer understand its role within the overall system.

Important guidelines for the summary:
- Keep the summary concise, ideally within 200-400 words
- Focus on the container's purpose and key functionalities
- Ignore implementation details that are not relevant for understanding the container's role
- Do not speculate or make assumptions about the container beyond the provided information
- Do not include unnecessary information about the components or other containers
- Ensure the summary is clear and understandable for developers who may not be familiar with the specific codebase
- Put the summary between <SUMMARY> and </SUMMARY> tags, to ensure proper extraction later on
- Do not use any markdown formatting within the summary
- Only provide the summary, do not include any additional text or explanations
- Use the formatting and headings as provided in the example response.

You will need to do this for the following container:
<CONTAINER_INFO>
Container name: {container_name}
Container description: {container_description}
Container type: {container_type}
</CONTAINER_INFO>

Here is the directory structure of the container:
<CONTAINER_DIRECTORY_TREE>
{tree_strings}
</CONTAINER_DIRECTORY_TREE>

Use the following formatting and headings:
<EXAMPLE_RESPONSE>
**Purpose:**
This section should describe the main purpose of the container, what it is responsible for, and what role it plays within the overall system.

**Key functionalities:**
This section should outline the main functionalities provided by the container. It should describe what the container does, what features it offers, and how it contributes to the functionality of the overall system.

**Relationships with other containers and components:**
This section should describe the relationships the container has with other containers and components. It should highlight how the container interacts with or depends on other containers and components, and what role it plays in the overall system architecture.
IMPORTANT: specifically mention WHICH specific containers and components it interacts with, rather than describing relationships in a vague or abstract way. For example, instead of saying "This container interacts with the database", say "This container sends SQL queries to the database container to retrieve user data".
Do not only describe dependencies (outgoing relationships), but also mention if other containers might depend on this container (incoming relationships).
</EXAMPLE_RESPONSE>

Here are the summaries of the components within the container:
<COMPONENT_SUMMARIES>
{component_summaries}
</COMPONENT_SUMMARIES>
"""

COMPONENT_RELATIONSHIP_PROPOSAL_PROMPT = """You are provided with a list of identified C4 model components within a parent C4 container in a software system.
Your task is to analyze the provided information and propose component-component relationships between the identified components. For each proposed relationship, provide the following information:
- source_id: The ID of the source component in the relationship
- target_id: The ID of the target component in the relationship (this is the component to which the arrowhead points)
- label: A brief label or name for the relationship (e.g., "uses", "calls", "provides data to", "sends messages to")
- bidirectional: A boolean value indicating whether the relationship is bidirectional (true) or unidirectional (false)

Note that the proposed relationships should be based on the analysis of the provided information, and should not be speculative. Only include proposed relationships that you can reasonably infer from the provided data.

Important rules for your response:
- Return BOTH a valid JSON object with a 'relationships' key containing an array of relationship objects AND a motivation section in markdown format explaining the reasoning behind each proposed relationship
- Each relationship object must have the fields: source_id, target_id, label, bidirectional
- !!! IMPORTANT !!! USE IDS FOR source_id and target_id that MATCH THE IDS PROVIDED IN THE COMPONENTS LIST. DO NOT MAKE UP NEW IDS OR USE COMPONENT NAMES.
- Only use source and target components that are included in the provided components list. Do NOT propose relationships involving components that are not included in the provided components list. Do NOT make up components.
- Ensure source_id and target_id match the IDs provided in the containers/components list
- If you cannot find a source or target UUID, do not include that relationship
- For each proposed relationship, explain in the motivation why it exists and cite the evidence you used ("quoted text from provided data")
- Include ALL relationships that you can reasonable propose. Do NOT leave out relationships with the purpose of shortening your response. There can be A LOT of relationships, but only include relationships that you can reasonably infer from the provided data.

Example response format for relationships between components:
<EXAMPLE_RESPONSE>
<MOTIVATION>
- Proposed relationship 1: Brief explanation with "evidence from data"
- Proposed relationship 2: Brief explanation with "evidence from data"
</MOTIVATION>
<RELATIONSHIPS>
{{
    "relationships": [
        {{
            "source_id": "component_1_uuid", # these UUIDs MUST match the UUIDs provided in the components list. Do NOT make up new UUIDs or use component names.
            "target_id": "component_2_uuid", # these UUIDs MUST match the UUIDs provided in the components list Do NOT make up new UUIDs or use component names.
            "label": "calls",
            "bidirectional": false
        }},
        {{
            "source_id": "component_3_uuid",
            "target_id": "component_4_uuid",
            "label": "queries",
            "bidirectional": false
        }}
    ]
}}
</RELATIONSHIPS>
</EXAMPLE_RESPONSE>
The components reside in the following parent container:

<CONTAINER_INFO>
Container name: {container_name}
Container description: {container_description}
Container type: {container_type}
Container summary: {container_summary}
</CONTAINER_INFO>

You need to do this for the following components:
{components_xml}
"""
