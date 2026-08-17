trigger OrgRecordCollectorTrigger on Account (after insert, after update, after undelete) {
    OrgRecordCollectorHandler.collectOrgRecords();
}
