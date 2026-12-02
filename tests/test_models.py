from pathlib import Path
import xml.etree.ElementTree as ET
import pytest

ROOT = Path(__file__).resolve().parents[1]
NS = {'b': 'http://www.omg.org/spec/BPMN/20100524/MODEL'}
MODELS = ROOT / 'models/bpmn/operational'
FILES = ['Hassan_MultiVendorTrading_Completed.bpmn', 'Arman_FoodSafetyIncident_Draft1.bpmn']

@pytest.fixture(params=FILES)
def model(request):
    return ET.parse(MODELS / request.param).getroot()

def test_unique_ids(model):
    ids = [e.get('id') for e in model.iter() if e.get('id')]
    assert len(ids) == len(set(ids))

def test_sequence_flow_references(model):
    for process in model.findall('b:process', NS):
        ids = {e.get('id') for e in process}
        for flow in process.findall('b:sequenceFlow', NS):
            assert flow.get('sourceRef') in ids
            assert flow.get('targetRef') in ids

def test_message_flow_references(model):
    ids = {e.get('id') for e in model.iter()}
    for flow in model.findall('.//b:messageFlow', NS):
        assert flow.get('sourceRef') in ids
        assert flow.get('targetRef') in ids

@pytest.mark.parametrize('filename,task_id', [
    (FILES[0], 'Activity_0n4ondn'), (FILES[0], 'Activity_1wvd9da'),
    (FILES[0], 'Activity_005i2j3'), (FILES[1], 'Task_IsolateBatch'),
    (FILES[1], 'Task_QueryLogs'), (FILES[1], 'Task_RecallAndRefund'),
    (FILES[1], 'Task_ClearBatch'), (FILES[1], 'Task_CloseAndNotify'),
])
def test_required_activity_exists(filename, task_id):
    root = ET.parse(MODELS / filename).getroot()
    assert any(e.get('id') == task_id for e in root.iter())
