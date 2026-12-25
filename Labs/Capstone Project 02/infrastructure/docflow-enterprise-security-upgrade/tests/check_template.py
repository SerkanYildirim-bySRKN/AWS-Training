"""Static CloudFormation graph/contract checks (requires PyYAML; not AWS validation)."""
from pathlib import Path
import ast
import re
import yaml
ROOT = Path(__file__).resolve().parents[1]
path = ROOT/"template.yaml"

class Loader(yaml.SafeLoader):
    pass

def mapping(loader,node):
    result = {}
    for key,value in node.value:
        name = loader.construct_object(key,deep=True)
        if name in result:
            raise ValueError(f"Duplicate YAML key: {name}")
        result[name] = loader.construct_object(value,deep=True)
    return result

def intrinsic(loader, tag, node):
    if isinstance(node,yaml.ScalarNode):
        value=loader.construct_scalar(node)
    elif isinstance(node,yaml.SequenceNode):
        value=loader.construct_sequence(node,deep=True)
    else:
        value=loader.construct_mapping(node,deep=True)
    return {"!"+tag:value}

Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,mapping)
Loader.add_multi_constructor("!",intrinsic)
data = yaml.load(path.read_text(), Loader=Loader)
resources = data["Resources"]
known = set(resources)|set(data["Parameters"])|{"AWS::AccountId","AWS::Region","AWS::StackName","AWS::Partition","AWS::URLSuffix","AWS::NoValue"}
graph = {name:set() for name in resources}
def inspect(obj,owner):
    if isinstance(obj,dict):
        for key,val in obj.items():
            if key=="!Ref":
                assert val in known,(owner,val)
                if owner in graph and val in graph: graph[owner].add(val)
            elif key=="!GetAtt":
                ref=val.split(".")[0] if isinstance(val,str) else val[0]
                assert ref in resources,(owner,val)
                if owner in graph: graph[owner].add(ref)
            elif key=="!Sub":
                val=val[0] if isinstance(val,list) else val
                for v in re.findall(r'\$\{([^}]+)\}',val):
                    ref=v.split(".")[0]
                    assert ref in known,(owner,ref)
                    if owner in graph and ref in graph: graph[owner].add(ref)
            elif key=="DependsOn":
                for ref in val if isinstance(val,list) else [val]:
                    assert ref in graph
                    graph[owner].add(ref)
            else:
                inspect(val,owner)
    elif isinstance(obj,list):
        for x in obj: inspect(x,owner)
for name,res in resources.items(): inspect(res,name)
for name,out in data["Outputs"].items(): inspect(out,"Output:"+name)
visiting=set()
visited=set()
def visit(name):
    if name in visiting: raise ValueError("Dependency cycle at "+name)
    if name in visited: return
    visiting.add(name)
    for dep in graph[name]: visit(dep)
    visiting.remove(name)
    visited.add(name)
for name in graph: visit(name)
assert path.stat().st_size<=1048576
for logical,filename in (("ApiFunction","api"),("DispatcherFunction","dispatcher"),("WorkerFunction","worker")):
    source = resources[logical]["Properties"]["Code"]["ZipFile"]
    assert source.rstrip() == (ROOT/"src"/(filename+".py")).read_text().rstrip()
    ast.parse(source)
route_names = [r for r in resources.values() if r["Type"]=="AWS::ApiGatewayV2::Route"]
assert len(route_names)==4 and all(r["Properties"]["AuthorizationType"]=="AWS_IAM" for r in route_names)
sqs = resources["IntakeQueue"]["Properties"]
assert sqs["VisibilityTimeout"]>=6*resources["DispatcherFunction"]["Properties"]["Timeout"]
assert sqs["RedrivePolicy"]["maxReceiveCount"]>=5
definition=resources["Workflow"]["Properties"]["Definition"]
states=definition["States"]
reached=set()
def reachable(name):
    assert name in states,name
    if name in reached: return
    reached.add(name)
    state=states[name]
    for key in ("Next","Default"):
        if key in state: reachable(state[key])
    for key in ("Choices","Catch"):
        for x in state.get(key,[]): reachable(x["Next"])
reachable(definition["StartAt"])
assert reached==set(states),(reached,set(states))
print(f"Static checks passed: {len(resources)} resources, {len(states)} workflow states, 4 IAM routes, {path.stat().st_size} bytes, no dependency cycle.")

assert definition["StartAt"] == "CheckMalwareScan"
assert states["EvaluateMalwareScan"]["Choices"][0] == {"Variable":"$.scanStatus", "StringEquals":"NO_THREATS_FOUND", "Next":"ValidateAndStart"}
assert states["SetMalwareDetected"]["Result"]["Error"] == "MalwareDetected"
assert resources["MalwareProtectionPlan"]["Properties"]["Actions"]["Tagging"]["Status"] == "ENABLED"
assert resources["MalwareProtectionPlan"]["Properties"]["ProtectedResource"]["S3Bucket"]["ObjectPrefixes"] == ["incoming/"]
assert resources["InputBucket"]["Properties"]["NotificationConfiguration"]["EventBridgeConfiguration"]["EventBridgeEnabled"] is True
policy=resources["InputBucketPolicy"]["Properties"]["PolicyDocument"]["Statement"]
assert next(st for st in policy if st.get("Sid")=="DenyReadUnlessMalwareScanClean")["Condition"]["StringNotEquals"]["s3:ExistingObjectTag/GuardDutyMalwareScanStatus"]=="NO_THREATS_FOUND"
print("Malware gate and scoped S3 plan static checks passed.")
